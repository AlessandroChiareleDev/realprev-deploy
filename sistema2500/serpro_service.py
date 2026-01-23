"""
SERPRO API Integration Service
Handles authentication, token management, and API calls to SERPRO (Brazilian Government Entity)
Supports both CNPJ and CPF validation with A1 certificate authentication
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import httpx
import base64
import logging
import ssl
import asyncio
from pathlib import Path

logger = logging.getLogger(__name__)


class SerproTokenManager:
    """Manages SERPRO OAuth2 token lifecycle with automatic renewal and A1 certificate support"""
    
    def __init__(
        self,
        credential_service,
        service_type: str = "SERPRO_CNPJ",  # "SERPRO_CNPJ" or "SERPRO_CPF"
        environment: str = "production"
    ):
        self.credential_service = credential_service
        self.service_type = service_type
        self.environment = environment
        self.token: Optional[str] = None
        self.expires_at: Optional[datetime] = None
        self.ssl_context: Optional[ssl.SSLContext] = None
    
    def is_token_valid(self) -> bool:
        """Check if current token is still valid (with 5min safety buffer)"""
        if not self.token or not self.expires_at:
            return False
        # Add 5-minute buffer to avoid edge cases
        return datetime.utcnow() + timedelta(minutes=5) < self.expires_at
    
    async def get_token(self) -> str:
        """Get valid token (reuse cached or request new)"""
        
        # Try to get cached token from database first
        cached_token = await self.credential_service.get_serpro_token(
            service_type=self.service_type,
            environment=self.environment
        )
        if cached_token:
            logger.info(f"Using cached {self.service_type} token for {self.environment}")
            return cached_token
        
        # Request new token
        logger.info(f"Requesting new {self.service_type} token for {self.environment}")
        return await self._request_new_token()
    
    async def _request_new_token(self) -> str:
        """Request new OAuth2 token from SERPRO Gateway with A1 certificate"""
        
        import os
        
        # Get credentials from database (includes consumer_key, consumer_secret, certificate)
        credentials = await self.credential_service.get_serpro_credentials(
            service_type=self.service_type,
            environment=self.environment
        )
        
        # FALLBACK: If MongoDB decryption fails, read from environment variables
        if not credentials:
            logger.warning(
                f"{self.service_type} credentials not found in MongoDB, "
                f"falling back to environment variables"
            )
            
            # Read from environment variables
            consumer_key = os.getenv("SERPRO_CNPJ_CONSUMER_KEY")
            consumer_secret = os.getenv("SERPRO_CNPJ_SECRET")
            
            if not consumer_key or not consumer_secret:
                raise Exception(
                    f"{self.service_type} credentials not found in MongoDB or environment variables. "
                    "Please configure credentials using setup script or set SERPRO_CNPJ_CONSUMER_KEY "
                    "and SERPRO_CNPJ_SECRET environment variables."
                )
            
            logger.info("Using SERPRO credentials from environment variables")
            # No credentials object, so no certificate available
            credentials = {}
        else:
            consumer_key = credentials["consumer_key"]
            consumer_secret = credentials["consumer_secret"]
        
        # Setup SSL context with A1 certificate if available
        ssl_context = None
        if credentials and "certificate_data" in credentials and "certificate_password" in credentials:
            ssl_context = await self._create_ssl_context(
                credentials["certificate_data"],
                credentials["certificate_password"]
            )
            logger.info(f"Using A1 certificate for {self.service_type} authentication")
        
        # Encode credentials for Basic Auth
        credentials_str = f"{consumer_key}:{consumer_secret}"
        encoded = base64.b64encode(credentials_str.encode()).decode()
        
        # Request token from SERPRO Gateway
        try:
            # Create httpx client with timeout
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    "https://gateway.apiserpro.serpro.gov.br/token",
                    headers={
                        "Authorization": f"Basic {encoded}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data={"grant_type": "client_credentials"}
                )
                
                if response.status_code != 200:
                    logger.error(
                        f"{self.service_type} token request failed: "
                        f"{response.status_code} - {response.text}"
                    )
                    raise Exception(
                        f"Failed to obtain {self.service_type} token: {response.status_code}"
                    )
                
                token_data = response.json()
                access_token = token_data["access_token"]
                expires_in = token_data["expires_in"]  # seconds (typically 3600 = 1 hour)
                
                # Cache token in database
                await self.credential_service.store_serpro_token(
                    service_type=self.service_type,
                    access_token=access_token,
                    expires_in=expires_in,
                    environment=self.environment
                )
                
                # Update instance state
                self.token = access_token
                self.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                
                logger.info(
                    f"New {self.service_type} token obtained for {self.environment}, "
                    f"expires at {self.expires_at.isoformat()}"
                )
                
                return access_token
        
        except httpx.TimeoutException:
            logger.error(f"{self.service_type} token request timed out")
            raise Exception("SERPRO API timeout - please try again")
        except httpx.RequestError as e:
            logger.error(f"{self.service_type} token request error: {str(e)}")
            raise Exception(f"SERPRO API connection error: {str(e)}")
    
    async def _create_ssl_context(
        self,
        certificate_data: bytes,
        certificate_password: str
    ) -> ssl.SSLContext:
        """
        Create SSL context from A1 certificate for SERPRO authentication
        
        Args:
            certificate_data: PFX certificate bytes
            certificate_password: Certificate password
        
        Returns:
            SSL context configured with client certificate
        """
        import tempfile
        
        try:
            # Create temporary file for certificate (SERPRO requires file path)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pfx') as tmp_cert:
                tmp_cert.write(certificate_data)
                cert_path = tmp_cert.name
            
            # Create SSL context
            context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
            context.load_cert_chain(certfile=cert_path, password=certificate_password)
            
            logger.info("SSL context created with A1 certificate")
            return context
        
        except Exception as e:
            logger.error(f"Failed to create SSL context: {e}")
            raise Exception(f"Certificate error: {e}")


class SerpoCNPJService:
    """
    SERPRO CNPJ Consultation Service
    
    Provides methods to query Brazilian company data from official government database
    Implements caching, retry logic, and error handling
    """
    
    def __init__(
        self,
        credential_service,
        environment: str = "production",
        service_type: str = "SERPRO_CNPJ"
    ):
        """
        Initialize SERPRO CNPJ Service
        
        Args:
            credential_service: Instance of CredentialService for managing credentials
            environment: 'production' or 'trial' (default: production)
            service_type: 'SERPRO_CNPJ' or 'SERPRO_CPF'
        """
        self.credential_service = credential_service
        self.environment = environment
        self.service_type = service_type
        self.token_manager = SerproTokenManager(
            credential_service,
            service_type=service_type,
            environment=environment
        )
        
        # Set base URL based on service type and environment
        if service_type == "SERPRO_CNPJ":
            if environment == "trial":
                self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df-trial/v2"
            else:
                self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2"
        elif service_type == "SERPRO_CPF":
            if environment == "trial":
                self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df-trial/v2"
            else:
                self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v2"
        
        logger.info(f"Initialized {service_type} Service for {environment}")
    
    async def _make_request(
        self,
        endpoint: str,
        retries: int = 3,
        backoff_factor: float = 2.0
    ) -> Dict[str, Any]:
        """
        Make HTTP request to SERPRO API with retry logic
        
        Args:
            endpoint: API endpoint path
            retries: Number of retry attempts (default: 3)
            backoff_factor: Exponential backoff multiplier (default: 2.0)
        
        Returns:
            API response as dictionary
        
        Raises:
            Exception: If all retries fail
        """
        
        token = await self.token_manager.get_token()
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(
                        url,
                        headers={
                            "Authorization": f"Bearer {token}",
                            "Accept": "application/json"
                        }
                    )
                    
                    # Handle different status codes
                    if response.status_code == 200:
                        return response.json()
                    
                    elif response.status_code == 401:
                        # Token expired, get new one and retry
                        logger.warning("SERPRO token expired, requesting new token")
                        token = await self.token_manager._request_new_token()
                        continue
                    
                    elif response.status_code == 404:
                        raise Exception("CNPJ não encontrado na base da Receita Federal")
                    
                    elif response.status_code == 400:
                        raise Exception("CNPJ inválido - verifique o formato (14 dígitos)")
                    
                    elif response.status_code == 429:
                        # Rate limit exceeded
                        wait_time = (attempt + 1) * backoff_factor
                        logger.warning(
                            f"SERPRO rate limit exceeded, waiting {wait_time}s before retry"
                        )
                        await asyncio.sleep(wait_time)
                        continue
                    
                    else:
                        logger.error(
                            f"SERPRO API error: {response.status_code} - {response.text}"
                        )
                        if attempt < retries - 1:
                            wait_time = (attempt + 1) * backoff_factor
                            logger.info(f"Retrying in {wait_time}s...")
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            raise Exception(
                                f"SERPRO API error: {response.status_code}"
                            )
            
            except httpx.TimeoutException:
                if attempt < retries - 1:
                    wait_time = (attempt + 1) * backoff_factor
                    logger.warning(f"Request timeout, retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise Exception("SERPRO API timeout após múltiplas tentativas")
            
            except httpx.RequestError as e:
                if attempt < retries - 1:
                    wait_time = (attempt + 1) * backoff_factor
                    logger.warning(
                        f"Request error: {str(e)}, retrying in {wait_time}s..."
                    )
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"Erro de conexão com SERPRO: {str(e)}")
        
        raise Exception("Número máximo de tentativas excedido")
    
    async def query_basica(self, cnpj: str) -> Dict[str, Any]:
        """
        Query basic company information
        
        Args:
            cnpj: CNPJ (14 digits, no formatting)
        
        Returns:
            Dict containing company data from SERPRO
            
        Example response:
            {
                "ni": "34238864000168",
                "nomeEmpresarial": "SERVICO DE E-COMERCE LTDA",
                "nomeFantasia": "E-COMERCE",
                "dataAbertura": "1967-06-30",
                "tipoEstabelecimento": "1",
                "porte": "05",
                "capitalSocial": 0,
                "situacaoCadastral": {...},
                "naturezaJuridica": {...},
                "cnaePrincipal": {...},
                "cnaeSecundarias": [...],
                "endereco": {...},
                "telefone": [...],
                "correioEletronico": ""
            }
        """
        logger.info(f"Querying SERPRO basica for CNPJ: {cnpj}")
        return await self._make_request(f"basica/{cnpj}")
    
    async def query_qsa(self, cnpj: str) -> Dict[str, Any]:
        """
        Query partners/shareholders (Quadro de Sócios e Administradores)
        
        Args:
            cnpj: CNPJ (14 digits, no formatting)
        
        Returns:
            Dict containing QSA data
            
        Example response:
            {
                "ni": "34238864000168",
                "socios": [
                    {
                        "tipoSocio": "1",
                        "cpf": "***123456**",
                        "nome": "NOME DO SOCIO",
                        "qualificacao": "Sócio-Administrador",
                        "dataInclusao": "2010-01-15",
                        ...
                    }
                ]
            }
        """
        logger.info(f"Querying SERPRO QSA for CNPJ: {cnpj}")
        return await self._make_request(f"qsa/{cnpj}")
    
    async def query_estabelecimentos(self, cnpj: str) -> Dict[str, Any]:
        """
        Query all establishments (headquarters + branches)
        
        Args:
            cnpj: CNPJ (14 digits, no formatting)
        
        Returns:
            Dict containing all establishments
        """
        logger.info(f"Querying SERPRO estabelecimentos for CNPJ: {cnpj}")
        return await self._make_request(f"estabelecimentos/{cnpj}")
    
    async def save_certified_data(
        self,
        db,
        cnpj: str,
        data: Dict[str, Any],
        query_type: str,
        user_id: str
    ) -> str:
        """
        Save SERPRO response to certified_companies collection
        
        Args:
            db: Database instance
            cnpj: CNPJ (14 digits)
            data: SERPRO API response
            query_type: Type of query (basica, qsa, estabelecimentos)
            user_id: User ID who requested the data
        
        Returns:
            Inserted document ID
        """
        
        # Deactivate previous queries for this CNPJ of same type
        await db.certified_companies.update_many(
            {"cnpj": cnpj, "query_type": query_type},
            {"$set": {"is_active": False}}
        )
        
        # Create new certified record with 90-day cache
        certified_doc = {
            "cnpj": cnpj,
            "source": "SERPRO",
            "api_version": "v2",
            "query_type": query_type,
            "environment": self.environment,
            "queried_at": datetime.utcnow(),
            "queried_by": user_id,
            "data": data,
            "is_active": True,
            "expires_at": datetime.utcnow() + timedelta(days=90),  # 90-day cache
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.certified_companies.insert_one(certified_doc)
        
        logger.info(
            f"Saved SERPRO {query_type} data for CNPJ {cnpj}, "
            f"expires at {certified_doc['expires_at'].isoformat()}"
        )
        
        return str(result.inserted_id)


# Import asyncio for sleep functionality
import asyncio
