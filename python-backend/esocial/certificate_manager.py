"""
Gerenciador de Certificados Digitais A1
Validação, leitura e manipulação de certificados .pfx
"""

from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.backends import default_backend
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
from datetime import datetime
import hashlib
import os
import base64


class CertificateManager:
    """Gerencia certificados digitais A1"""
    
    # Chave fixa para criptografia (em produção, usar variável de ambiente)
    # Chave Fernet válida de 32 bytes
    _ENCRYPTION_KEY = b'VeO-WGEJAv51ZXFdGO0MV06Bl2lI1XkYMiqV_WOpy_g='
    
    @staticmethod
    def encrypt_password(password: str) -> str:
        """Criptografa a senha para armazenamento seguro"""
        f = Fernet(CertificateManager._ENCRYPTION_KEY)
        encrypted = f.encrypt(password.encode())
        return encrypted.decode()
    
    @staticmethod
    def decrypt_password(encrypted_password: str) -> str:
        """Descriptografa a senha armazenada"""
        f = Fernet(CertificateManager._ENCRYPTION_KEY)
        decrypted = f.decrypt(encrypted_password.encode())
        return decrypted.decode()
    
    @staticmethod
    def validate_pfx(pfx_data: bytes, password: str) -> dict:
        """
        Valida certificado PFX e extrai informações
        
        Args:
            pfx_data: Conteúdo binário do arquivo .pfx
            password: Senha do certificado
            
        Returns:
            dict com informações do certificado
            
        Raises:
            ValueError: Se senha incorreta ou certificado inválido
        """
        try:
            # Carregar certificado
            private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                pfx_data,
                password.encode(),
                backend=default_backend()
            )
            
            if certificate is None:
                raise ValueError("Certificado não encontrado no arquivo PFX")
            
            # Extrair informações
            subject = certificate.subject
            issuer = certificate.issuer
            
            # Extrair CNPJ do subject (OID 2.5.4.5 = serialNumber)
            cnpj = None
            for attribute in subject:
                if attribute.oid.dotted_string == "2.5.4.5":  # serialNumber
                    serial_number = attribute.value
                    # CNPJ geralmente está no formato "CNPJ:12345678000190"
                    if ":" in serial_number:
                        cnpj = serial_number.split(":")[-1]
                    else:
                        cnpj = serial_number
                    break
            
            # Nome do titular
            nome_titular = None
            for attribute in subject:
                if attribute.oid == x509.oid.NameOID.COMMON_NAME:
                    nome_titular = attribute.value
                    break
            
            # Emissor (CA)
            emissor = None
            for attribute in issuer:
                if attribute.oid == x509.oid.NameOID.COMMON_NAME:
                    emissor = attribute.value
                    break
            
            # Número de série
            numero_serie = format(certificate.serial_number, 'x').upper()
            
            # Validade
            validade = certificate.not_valid_after_utc.replace(tzinfo=None)
            
            # Verificar se está vencido
            if validade < datetime.now():
                raise ValueError("Certificado vencido")
            
            return {
                "cnpj": cnpj,
                "nome_titular": nome_titular or "Não identificado",
                "emissor": emissor or "Não identificado",
                "numero_serie": numero_serie,
                "validade": validade,
                "valido": True
            }
            
        except Exception as e:
            if "password" in str(e).lower() or "decrypt" in str(e).lower():
                raise ValueError("Senha do certificado incorreta")
            raise ValueError(f"Erro ao validar certificado: {str(e)}")
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Gera hash SHA256 da senha"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verifica se a senha corresponde ao hash"""
        return hashlib.sha256(password.encode()).hexdigest() == password_hash
    
    @staticmethod
    def save_certificate(pfx_data: bytes, cnpj: str, numero_serie: str) -> str:
        """
        Salva arquivo PFX no disco
        
        Args:
            pfx_data: Conteúdo binário do certificado
            cnpj: CNPJ do empregador
            numero_serie: Número de série do certificado
            
        Returns:
            Caminho do arquivo salvo
        """
        # Diretório para certificados
        cert_dir = os.path.join(os.path.dirname(__file__), "..", "certificados")
        os.makedirs(cert_dir, exist_ok=True)
        
        # Nome do arquivo: cert_{CNPJ}_{NumeroSerie}.pfx
        filename = f"cert_{cnpj}_{numero_serie}.pfx"
        filepath = os.path.join(cert_dir, filename)
        
        # Salvar arquivo
        with open(filepath, 'wb') as f:
            f.write(pfx_data)
        
        return filepath
    
    @staticmethod
    def load_certificate(filepath: str, password: str):
        """
        Carrega certificado do disco
        
        Args:
            filepath: Caminho do arquivo .pfx
            password: Senha do certificado
            
        Returns:
            Tupla (private_key, certificate, additional_certs)
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError("Arquivo de certificado não encontrado")
        
        with open(filepath, 'rb') as f:
            pfx_data = f.read()
        
        try:
            private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                pfx_data,
                password.encode(),
                backend=default_backend()
            )
            return private_key, certificate, additional_certs
        except Exception as e:
            if "password" in str(e).lower() or "decrypt" in str(e).lower():
                raise ValueError("Senha do certificado incorreta")
            raise ValueError(f"Erro ao carregar certificado: {str(e)}")
