"""
SERPRO API Integration Service for S-2501
Consulta CNPJ/CPF na Receita Federal via SERPRO

Based on S-2500 implementation with simplifications for S-2501
"""

import os
import base64
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

# Ensure .env is loaded
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


class SerproTokenManager:
    """Manages SERPRO OAuth2 token lifecycle"""
    
    def __init__(self, service_type: str = "SERPRO_CNPJ", environment: str = "production"):
        self.service_type = service_type
        self.environment = environment
        self.token: Optional[str] = None
        self.expires_at: Optional[datetime] = None
        
        # Get credentials from environment (same as sistema2500)
        # CPF, CNPJ, CAEPF can have different credentials or share the same
        if service_type == "SERPRO_CPF":
            self.consumer_key = os.getenv("SERPRO_CPF_CONSUMER_KEY") or os.getenv("SERPRO_CNPJ_CONSUMER_KEY", "")
            self.consumer_secret = os.getenv("SERPRO_CPF_SECRET") or os.getenv("SERPRO_CNPJ_SECRET", "")
        elif service_type == "SERPRO_CAEPF":
            # CAEPF/Simples podem usar credenciais específicas ou compartilhar com CPF/CNPJ
            self.consumer_key = os.getenv("SERPRO_CAEPF_CONSUMER_KEY") or os.getenv("SERPRO_CNPJ_CONSUMER_KEY", "")
            self.consumer_secret = os.getenv("SERPRO_CAEPF_SECRET") or os.getenv("SERPRO_CNPJ_SECRET", "")
        else:
            self.consumer_key = os.getenv("SERPRO_CNPJ_CONSUMER_KEY", "")
            self.consumer_secret = os.getenv("SERPRO_CNPJ_SECRET", "")
    
    def is_token_valid(self) -> bool:
        """Check if current token is still valid (with 5min safety buffer)"""
        if not self.token or not self.expires_at:
            return False
        return datetime.utcnow() + timedelta(minutes=5) < self.expires_at
    
    async def get_token(self) -> str:
        """Get valid token (reuse cached or request new)"""
        if self.is_token_valid():
            return self.token
        
        logger.info(f"Requesting new {self.service_type} token")
        return await self._request_new_token()
    
    async def _request_new_token(self) -> str:
        """Request new OAuth2 token from SERPRO Gateway"""
        import httpx
        
        if not self.consumer_key or not self.consumer_secret:
            raise Exception(
                "SERPRO credentials not configured. "
                "Set SERPRO_CONSUMER_KEY and SERPRO_CONSUMER_SECRET environment variables."
            )
        
        # Encode credentials for Basic Auth
        credentials_str = f"{self.consumer_key}:{self.consumer_secret}"
        encoded = base64.b64encode(credentials_str.encode()).decode()
        
        token_url = "https://gateway.apiserpro.serpro.gov.br/token"
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    token_url,
                    headers={
                        "Authorization": f"Basic {encoded}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data={"grant_type": "client_credentials"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.token = data["access_token"]
                    expires_in = data.get("expires_in", 3600)
                    self.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                    
                    logger.info(f"Token obtained, expires in {expires_in}s")
                    return self.token
                else:
                    logger.error(f"Token request failed: {response.status_code}")
                    raise Exception(f"SERPRO token error: {response.text}")
                    
        except httpx.TimeoutException:
            raise Exception("SERPRO API timeout")
        except httpx.RequestError as e:
            raise Exception(f"SERPRO connection error: {str(e)}")


class SerpoCNPJService:
    """
    SERPRO CNPJ Consultation Service
    Queries Brazilian company data from official government database
    """
    
    def __init__(self, environment: str = "production"):
        self.environment = environment
        self.token_manager = SerproTokenManager(
            service_type="SERPRO_CNPJ",
            environment=environment
        )
        
        # Set base URL
        if environment == "trial":
            self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df-trial/v2"
        else:
            self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2"
        
        logger.info(f"Initialized CNPJ Service for {environment}")
    
    async def _make_request(self, endpoint: str, retries: int = 3) -> Dict[str, Any]:
        """Make HTTP request to SERPRO API with retry logic"""
        import httpx
        
        token = await self.token_manager.get_token()
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(
                        url,
                        headers={"Authorization": f"Bearer {token}"}
                    )
                    
                    if response.status_code == 200:
                        return response.json()
                    elif response.status_code == 401:
                        # Token expired, get new one and retry
                        self.token_manager.token = None
                        token = await self.token_manager.get_token()
                        continue
                    elif response.status_code == 404:
                        raise Exception("CNPJ não encontrado")
                    elif response.status_code == 400:
                        raise Exception("CNPJ inválido")
                    else:
                        raise Exception(f"SERPRO error: {response.status_code}")
                        
            except httpx.TimeoutException:
                if attempt < retries - 1:
                    continue
                raise Exception("SERPRO API timeout")
        
        raise Exception("Max retries exceeded")
    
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
                "nomeEmpresarial": "EMPRESA LTDA",
                "nomeFantasia": "EMPRESA",
                "naturezaJuridica": {"codigo": "2062", "descricao": "..."},
                "cnaePrincipal": {"codigo": "4712100", "descricao": "..."},
                "endereco": {...},
                ...
            }
        """
        # Clean CNPJ
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        if len(cnpj_clean) != 14:
            raise Exception("CNPJ deve ter 14 dígitos")
        
        logger.info(f"Querying SERPRO for CNPJ: {cnpj_clean}")
        return await self._make_request(f"basica/{cnpj_clean}")


class SerpoCPFService:
    """
    SERPRO CPF Consultation Service
    Queries Brazilian person data from official government database
    """
    
    def __init__(self, environment: str = "production"):
        self.environment = environment
        self.token_manager = SerproTokenManager(
            service_type="SERPRO_CPF",
            environment=environment
        )
        
        # Set base URL - v2 for production (same as sistema2500)
        if environment == "trial":
            self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df-trial/v2"
        else:
            self.base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v2"
        
        logger.info(f"Initialized CPF Service for {environment}")
    
    async def _make_request(self, endpoint: str, retries: int = 3) -> Dict[str, Any]:
        """Make HTTP request to SERPRO API with retry logic"""
        import httpx
        
        token = await self.token_manager.get_token()
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(
                        url,
                        headers={"Authorization": f"Bearer {token}"}
                    )
                    
                    if response.status_code in [200, 206]:  # 206 = Partial Content (dados parciais)
                        return response.json()
                    elif response.status_code == 401:
                        self.token_manager.token = None
                        token = await self.token_manager.get_token()
                        continue
                    elif response.status_code == 404:
                        raise Exception("CPF não encontrado")
                    elif response.status_code == 400:
                        raise Exception("CPF inválido")
                    else:
                        raise Exception(f"SERPRO error: {response.status_code}")
                        
            except httpx.TimeoutException:
                if attempt < retries - 1:
                    continue
                raise Exception("SERPRO API timeout")
        
        raise Exception("Max retries exceeded")
    
    async def query(self, cpf: str) -> Dict[str, Any]:
        """
        Query person information by CPF
        
        Args:
            cpf: CPF (11 digits, no formatting)
        
        Returns:
            Dict containing person data from SERPRO
            
        Example response:
            {
                "ni": "12345678901",
                "nome": "NOME DA PESSOA",
                "nascimento": "01011990",
                "situacao": {"codigo": "0", "descricao": "Regular"}
            }
        """
        # Clean CPF
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        if len(cpf_clean) != 11:
            raise Exception("CPF deve ter 11 dígitos")
        
        logger.info(f"Querying SERPRO for CPF: {cpf_clean[:3]}***{cpf_clean[-2:]}")
        return await self._make_request(f"cpf/{cpf_clean}")


# ============================================================================
# SERPRO Cache Service (uses MongoDB)
# ============================================================================

class SerproSimplesCAEPFService:
    """
    SERPRO Simples Nacional e CAEPF Service
    Consulta dados fiscais de empresas (Simples/MEI) e CAEPF de pessoas físicas
    
    APIs:
    - Simples Nacional: https://gateway.apiserpro.serpro.gov.br/consulta-sn/v1/simples/{cnpj}
    - CAEPF: https://gateway.apiserpro.serpro.gov.br/consulta-caepf/v1/caepf/{cpf}
    """
    
    def __init__(self, environment: str = "production"):
        self.environment = environment
        # Usa as mesmas credenciais do CNPJ (confirmado funcionando)
        self.token_manager = SerproTokenManager(
            service_type="SERPRO_CAEPF",
            environment=environment
        )
        
        # URLs das APIs SERPRO
        self.simples_url = "https://gateway.apiserpro.serpro.gov.br/consulta-sn/v1/simples"
        self.caepf_url = "https://gateway.apiserpro.serpro.gov.br/consulta-caepf/v1/caepf"
        
        logger.info(f"Initialized Simples/CAEPF Service for {environment}")
    
    async def _make_request(self, url: str, retries: int = 3) -> Dict[str, Any]:
        """Make HTTP request to SERPRO API"""
        import httpx
        
        token = await self.token_manager.get_token()
        
        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(
                        url,
                        headers={"Authorization": f"Bearer {token}"}
                    )
                    
                    if response.status_code == 200:
                        return response.json()
                    elif response.status_code == 401:
                        # Token expired, get new one and retry
                        self.token_manager.token = None
                        token = await self.token_manager.get_token()
                        continue
                    elif response.status_code == 404:
                        return {"erro": "nao_encontrado", "status": 404}
                    elif response.status_code == 400:
                        return {"erro": "invalido", "status": 400}
                    else:
                        return {"erro": f"status_{response.status_code}", "status": response.status_code}
                        
            except httpx.TimeoutException:
                if attempt < retries - 1:
                    continue
                return {"erro": "timeout", "status": 408}
            except httpx.RequestError as e:
                return {"erro": str(e), "status": 500}
        
        return {"erro": "max_retries", "status": 500}
    
    async def consultar_simples(self, cnpj: str) -> Dict[str, Any]:
        """
        Consulta Simples Nacional por CNPJ
        
        Primeiro tenta API SERPRO, se falhar usa CNPJá (API pública gratuita)
        
        Args:
            cnpj: CNPJ (14 dígitos, com ou sem formatação)
        
        Returns:
            Dict com dados do Simples Nacional
        """
        import httpx
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        if len(cnpj_clean) != 14:
            return {"erro": "CNPJ deve ter 14 dígitos", "status": 400}
        
        # 1. Tentar SERPRO primeiro
        logger.info(f"Consultando Simples Nacional SERPRO para CNPJ: {cnpj_clean[:8]}***")
        url = f"{self.simples_url}/{cnpj_clean}"
        
        result = await self._make_request(url)
        
        # Se SERPRO retornou dados válidos
        if not result.get("erro") and result.get("situacaoSimples"):
            is_simples = result.get("situacaoSimples") == "OPTANTE"
            is_mei = result.get("situacaoSimei") == "ENQUADRADO"
            logger.info(f"SERPRO OK: {result.get('situacaoSimples')}")
            return {
                "ni": result.get("ni", cnpj_clean),
                "optante_simples": is_simples,
                "optante_mei": is_mei,
                "situacao_simples": result.get("situacaoSimples", ""),
                "situacao_mei": result.get("situacaoSimei", ""),
                # Só mostrar data se for optante
                "data_opcao_simples": result.get("dataOpcaoSimples") if is_simples else None,
                "data_baixa_simples": result.get("dataBaixaSimples"),
                "data_exclusao_simples": result.get("dataExclusaoSimples"),
                "data_opcao_mei": result.get("dataOpcaoSimei") if is_mei else None,
                "data_baixa_mei": result.get("dataBaixaSimei"),
                "data_consulta": datetime.utcnow().isoformat(),
                "from_serpro": True
            }
        
        # 2. Fallback para CNPJá (API pública gratuita)
        logger.info(f"SERPRO falhou ({result.get('erro', 'sem dados')}), tentando CNPJá...")
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                cnpja_resp = await client.get(f"https://publica.cnpj.ws/cnpj/{cnpj_clean}")
                
                if cnpja_resp.status_code == 200:
                    data = cnpja_resp.json()
                    simples = data.get("simples", {})
                    
                    # CNPJá retorna "Sim" ou "Não" como strings
                    is_simples = simples.get("simples", "").lower() == "sim" if simples else False
                    is_mei = simples.get("mei", "").lower() == "sim" if simples else False
                    
                    logger.info(f"CNPJá OK: Simples={is_simples}, MEI={is_mei}")
                    
                    return {
                        "ni": cnpj_clean,
                        "optante_simples": is_simples,
                        "optante_mei": is_mei,
                        "situacao_simples": "OPTANTE" if is_simples else "NAO_OPTANTE",
                        "situacao_mei": "ENQUADRADO" if is_mei else "NAO_ENQUADRADO",
                        # Só mostrar data se for optante
                        "data_opcao_simples": simples.get("data_opcao_simples") if is_simples else None,
                        "data_opcao_mei": simples.get("data_opcao_mei") if is_mei else None,
                        "data_consulta": datetime.utcnow().isoformat(),
                        "from_cnpja": True
                    }
                elif cnpja_resp.status_code == 429:
                    logger.warning("CNPJá rate limit (5 req/min)")
                else:
                    logger.warning(f"CNPJá retornou {cnpja_resp.status_code}")
                    
        except Exception as e:
            logger.error(f"Erro CNPJá: {e}")
        
        # 3. Se nenhum funcionou, retornar não optante
        return {
            "ni": cnpj_clean,
            "optante_simples": False,
            "optante_mei": False,
            "situacao_simples": "NAO_OPTANTE",
            "situacao_mei": "NAO_ENQUADRADO",
            "data_consulta": datetime.utcnow().isoformat(),
            "from_serpro": False,
            "erro_consulta": True
        }
    
    async def consultar_caepf(self, cpf: str) -> Dict[str, Any]:
        """
        Consulta CAEPF por CPF
        
        CAEPF = Cadastro de Atividade Econômica da Pessoa Física
        Substitui o antigo CEI para produtores rurais, segurados especiais, etc.
        
        Args:
            cpf: CPF (11 dígitos, com ou sem formatação)
        
        Returns:
            Dict com inscrições CAEPF encontradas
        """
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        if len(cpf_clean) != 11:
            return {"erro": "CPF deve ter 11 dígitos", "status": 400}
        
        logger.info(f"Consultando CAEPF para CPF: {cpf_clean[:3]}***{cpf_clean[-2:]}")
        url = f"{self.caepf_url}/{cpf_clean}"
        
        result = await self._make_request(url)
        
        if result.get("erro") == "nao_encontrado":
            return {
                "cpf": cpf_clean,
                "tem_inscricao": False,
                "inscricoes": [],
                "data_consulta": datetime.utcnow().isoformat(),
                "from_serpro": True
            }
        
        if result.get("erro"):
            return result
        
        # Processar resposta CAEPF
        inscricoes = result.get("inscricoes", []) or [result] if result.get("numeroInscricao") else []
        
        return {
            "cpf": cpf_clean,
            "tem_inscricao": len(inscricoes) > 0,
            "inscricoes": inscricoes,
            "data_consulta": datetime.utcnow().isoformat(),
            "from_serpro": True
        }


class SerproCacheService:
    """
    Caches SERPRO responses in MongoDB for 90 days
    """
    
    CACHE_DAYS = 90
    
    def __init__(self, mongo_db=None):
        self.db = mongo_db
        self.collection = mongo_db.serpro_cache if mongo_db else None
    
    async def get_cached_cnpj(self, cnpj: str) -> Optional[Dict[str, Any]]:
        """Get cached CNPJ data if not expired"""
        if not self.collection:
            return None
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        doc = await self.collection.find_one({
            "cnpj": cnpj_clean,
            "expires_at": {"$gt": datetime.utcnow()}
        })
        
        if doc:
            logger.info(f"Cache HIT for CNPJ {cnpj_clean}")
            return doc.get("data")
        
        logger.info(f"Cache MISS for CNPJ {cnpj_clean}")
        return None
    
    async def cache_cnpj(self, cnpj: str, data: Dict[str, Any], user_id: str = "system"):
        """Cache CNPJ data for 90 days"""
        if not self.collection:
            logger.warning("MongoDB not configured, skipping cache")
            return
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        await self.collection.update_one(
            {"cnpj": cnpj_clean},
            {
                "$set": {
                    "cnpj": cnpj_clean,
                    "data": data,
                    "source": "SERPRO",
                    "queried_at": datetime.utcnow(),
                    "queried_by": user_id,
                    "expires_at": datetime.utcnow() + timedelta(days=self.CACHE_DAYS)
                }
            },
            upsert=True
        )
        
        logger.info(f"Cached CNPJ {cnpj_clean} for {self.CACHE_DAYS} days")
    
    # Alias for backwards compatibility
    async def save_cnpj_cache(self, cnpj: str, data: Dict[str, Any], user_id: str = "system"):
        """Alias for cache_cnpj"""
        return await self.cache_cnpj(cnpj, data, user_id)

    async def get_cached_cpf(self, cpf: str) -> Optional[Dict[str, Any]]:
        """Get cached CPF data if not expired"""
        if not self.collection:
            return None
        
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        doc = await self.collection.find_one({
            "cpf": cpf_clean,
            "expires_at": {"$gt": datetime.utcnow()}
        })
        
        if doc:
            logger.info(f"Cache HIT for CPF")
            return doc.get("data")
        
        return None
    
    async def cache_cpf(self, cpf: str, data: Dict[str, Any], user_id: str = "system"):
        """Cache CPF data for 90 days"""
        if not self.collection:
            return
        
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        await self.collection.update_one(
            {"cpf": cpf_clean},
            {
                "$set": {
                    "cpf": cpf_clean,
                    "data": data,
                    "source": "SERPRO",
                    "queried_at": datetime.utcnow(),
                    "queried_by": user_id,
                    "expires_at": datetime.utcnow() + timedelta(days=self.CACHE_DAYS)
                }
            },
            upsert=True
        )
        
        logger.info(f"Cached CPF for {self.CACHE_DAYS} days")

    # Alias for backwards compatibility
    async def save_cpf_cache(self, cpf: str, data: Dict[str, Any], user_id: str = "system"):
        """Alias for cache_cpf"""
        return await self.cache_cpf(cpf, data, user_id)
