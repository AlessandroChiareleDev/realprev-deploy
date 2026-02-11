"""
Consulta protocolo S-5501 do eSocial
"""
from esocial.esocial_client import ESocialClient
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import json

# Buscar certificado ativo
db = SessionLocal()
certificado = db.query(models.Certificado).filter(models.Certificado.ativo == True).first()

if not certificado:
    print("❌ Nenhum certificado ativo encontrado")
    exit(1)

# Descriptografar senha
from esocial.certificate_manager import CertificateManager
senha = CertificateManager.decrypt_password(certificado.senha_encrypted)

# Caminho do certificado
import os
import ntpath
cert_filename = ntpath.basename(certificado.arquivo_path)
cert_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)

# Consultar
client = ESocialClient('producao_restrita')
protocolo = '1.2.202602.0000000000197353374'

print(f"🔍 Consultando protocolo: {protocolo}\n")

resultado = client.consultar_lote(protocolo, cert_path, senha)

print(json.dumps(resultado, indent=2, ensure_ascii=False))

db.close()
