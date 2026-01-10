"""
Credential Management Service
Securely stores and retrieves API credentials from MongoDB with encryption
"""

from typing import Optional, Dict, Any
from datetime import datetime
import logging

from services.encryption_service import get_encryption_service, DataClassification

logger = logging.getLogger(__name__)


class CredentialService:
    """
    Manages encrypted API credentials in MongoDB
    Uses LGPD encryption service for secure storage
    """
    
    COLLECTION_NAME = "api_credentials"
    
    def __init__(self, db):
        self.db = db
        self.collection = db[self.COLLECTION_NAME]
        self.encryption = get_encryption_service()
    
    async def store_serpro_credentials(
        self,
        service_type: str,  # "SERPRO_CNPJ" or "SERPRO_CPF"
        consumer_key: str,
        consumer_secret: str,
        environment: str = "production",
        certificate_path: Optional[str] = None,
        certificate_password: Optional[str] = None,
        updated_by: Optional[str] = None
    ) -> str:
        """
        Store SERPRO API credentials encrypted in MongoDB
        
        Args:
            service_type: Type of service (SERPRO_CNPJ, SERPRO_CPF)
            consumer_key: SERPRO Consumer Key
            consumer_secret: SERPRO Consumer Secret
            environment: Environment (production/trial)
            certificate_path: Path to A1 certificate (.pfx)
            certificate_password: Certificate password
            updated_by: User ID who updated credentials
        
        Returns:
            Credential document ID
        """
        
        # Check if credentials already exist
        existing = await self.collection.find_one({
            "service": service_type,
            "environment": environment
        })
        
        # Encrypt credentials using LGPD service
        consumer_key_id = self.encryption.encrypt_field(
            f"{service_type.lower()}_consumer_key",
            consumer_key,
            classification=DataClassification.HIGHLY_SENSITIVE
        )
        consumer_secret_id = self.encryption.encrypt_field(
            f"{service_type.lower()}_consumer_secret",
            consumer_secret,
            classification=DataClassification.HIGHLY_SENSITIVE
        )
        
        encrypted_data = {
            "service": service_type,
            "environment": environment,
            "consumer_key_encrypted_id": consumer_key_id,
            "consumer_secret_encrypted_id": consumer_secret_id,
            "is_active": True,
            "updated_at": datetime.utcnow(),
            "updated_by": updated_by
        }
        
        # Encrypt certificate if provided
        if certificate_path and certificate_password:
            try:
                # Read certificate file
                with open(certificate_path, 'rb') as cert_file:
                    cert_data = cert_file.read()
                
                # Encrypt certificate data and password
                cert_data_id = self.encryption.encrypt_field(
                    f"{service_type.lower()}_certificate",
                    cert_data.hex(),  # Convert bytes to hex string for storage
                    classification=DataClassification.HIGHLY_SENSITIVE
                )
                cert_password_id = self.encryption.encrypt_field(
                    f"{service_type.lower()}_cert_password",
                    certificate_password,
                    classification=DataClassification.HIGHLY_SENSITIVE
                )
                
                encrypted_data["certificate_encrypted_id"] = cert_data_id
                encrypted_data["certificate_password_encrypted_id"] = cert_password_id
                encrypted_data["certificate_path"] = certificate_path  # Store path for reference
                
                logger.info(f"Certificate encrypted for {service_type}")
            
            except Exception as e:
                logger.error(f"Failed to encrypt certificate: {e}")
                raise
        
        if existing:
            # Update existing credentials
            await self.collection.update_one(
                {"_id": existing["_id"]},
                {"$set": encrypted_data}
            )
            logger.info(f"Updated {service_type} credentials for {environment}")
            return str(existing["_id"])
        else:
            # Insert new credentials
            encrypted_data["created_at"] = datetime.utcnow()
            result = await self.collection.insert_one(encrypted_data)
            logger.info(f"Stored new {service_type} credentials for {environment}")
            return str(result.inserted_id)
    
    async def get_serpro_credentials(
        self,
        service_type: str,  # "SERPRO_CNPJ" or "SERPRO_CPF"
        environment: str = "production"
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve and decrypt SERPRO credentials
        
        Args:
            service_type: Type of service (SERPRO_CNPJ, SERPRO_CPF)
            environment: Environment (production/trial)
        
        Returns:
            Dict with consumer_key, consumer_secret, certificate_data, certificate_password
            or None if not found
        """
        
        credential_doc = await self.collection.find_one({
            "service": service_type,
            "environment": environment,
            "is_active": True
        })
        
        if not credential_doc:
            logger.warning(f"{service_type} credentials not found for {environment}")
            return None
        
        # Decrypt credentials using LGPD service
        try:
            consumer_key = self.encryption.decrypt_field(
                credential_doc["consumer_key_encrypted_id"],
                user_id="system",
                purpose=f"{service_type} API authentication"
            )
            consumer_secret = self.encryption.decrypt_field(
                credential_doc["consumer_secret_encrypted_id"],
                user_id="system",
                purpose=f"{service_type} API authentication"
            )
            
            result = {
                "consumer_key": consumer_key,
                "consumer_secret": consumer_secret
            }
            
            # Decrypt certificate if present
            if "certificate_encrypted_id" in credential_doc:
                cert_hex = self.encryption.decrypt_field(
                    credential_doc["certificate_encrypted_id"],
                    user_id="system",
                    purpose=f"{service_type} certificate access"
                )
                cert_password = self.encryption.decrypt_field(
                    credential_doc["certificate_password_encrypted_id"],
                    user_id="system",
                    purpose=f"{service_type} certificate access"
                )
                
                # Convert hex string back to bytes
                result["certificate_data"] = bytes.fromhex(cert_hex)
                result["certificate_password"] = cert_password
                result["certificate_path"] = credential_doc.get("certificate_path")
            
            return result
        
        except Exception as e:
            logger.error(f"Failed to decrypt {service_type} credentials: {e}")
            return None
    
    async def store_serpro_token(
        self,
        service_type: str,  # "SERPRO_CNPJ" or "SERPRO_CPF"
        access_token: str,
        expires_in: int,
        environment: str = "production"
    ):
        """
        Store SERPRO OAuth2 access token
        
        Args:
            service_type: Type of service (SERPRO_CNPJ, SERPRO_CPF)
            access_token: Bearer token
            expires_in: Token lifetime in seconds
            environment: Environment
        """
        
        from datetime import timedelta
        
        # Encrypt access token
        access_token_id = self.encryption.encrypt_field(
            f"{service_type.lower()}_access_token",
            access_token,
            classification=DataClassification.HIGHLY_SENSITIVE
        )
        
        await self.collection.update_one(
            {
                "service": service_type,
                "environment": environment
            },
            {
                "$set": {
                    "access_token_encrypted_id": access_token_id,
                    "token_expires_at": datetime.utcnow() + timedelta(seconds=expires_in),
                    "token_updated_at": datetime.utcnow()
                }
            }
        )
        
        logger.info(f"Stored {service_type} access token for {environment}")
    
    async def get_serpro_token(
        self,
        service_type: str,  # "SERPRO_CNPJ" or "SERPRO_CPF"
        environment: str = "production"
    ) -> Optional[str]:
        """
        Get valid SERPRO access token
        
        Args:
            service_type: Type of service (SERPRO_CNPJ, SERPRO_CPF)
            environment: Environment
        
        Returns:
            Access token if valid, None if expired or not found
        """
        
        credential_doc = await self.collection.find_one({
            "service": service_type,
            "environment": environment,
            "is_active": True
        })
        
        if not credential_doc or "access_token_encrypted_id" not in credential_doc:
            return None
        
        # Check if token is expired
        token_expires_at = credential_doc.get("token_expires_at")
        if not token_expires_at or datetime.utcnow() >= token_expires_at:
            logger.info(f"{service_type} token expired for {environment}")
            return None
        
        # Decrypt and return token
        try:
            return self.encryption.decrypt_field(
                credential_doc["access_token_encrypted_id"],
                user_id="system",
                purpose=f"{service_type} API request"
            )
        except Exception as e:
            logger.error(f"Failed to decrypt {service_type} token: {e}")
            return None
    
    async def deactivate_credentials(
        self,
        service: str,
        environment: str,
        updated_by: Optional[str] = None
    ):
        """
        Deactivate credentials (soft delete)
        """
        
        await self.collection.update_one(
            {
                "service": service,
                "environment": environment
            },
            {
                "$set": {
                    "is_active": False,
                    "deactivated_at": datetime.utcnow(),
                    "deactivated_by": updated_by
                }
            }
        )
        
        logger.info(f"Deactivated credentials for {service} ({environment})")
