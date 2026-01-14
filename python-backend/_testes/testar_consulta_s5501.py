"""
Teste manual de consulta S-5501 para diagnóstico
"""
import sys
sys.path.insert(0, '.')

from esocial.esocial_client import ESocialClient
from esocial.certificate_manager import CertificateManager
from database import SessionLocal
from models import Certificado, ReposWebService
import os

# Buscar certificado e registro mais recente
db = SessionLocal()

# Buscar registro com protocolo mais recente
record = db.query(ReposWebService).filter(
    ReposWebService.protocolo.isnot(None),
    ReposWebService.protocolo != ''
).order_by(ReposWebService.id.desc()).first()

if not record:
    print("❌ Nenhum registro com protocolo encontrado")
    exit()

print(f"📋 Registro selecionado:")
print(f"   ID: {record.id}")
print(f"   CPF: {record.cpfTrab}")
print(f"   Processo: {record.processo}")
print(f"   Protocolo: {record.protocolo}")
print(f"   Status: {record.status}")

# Buscar certificado
certificado = db.query(Certificado).filter(Certificado.ativo == True).first()
if not certificado:
    print("❌ Nenhum certificado ativo encontrado")
    exit()

print(f"\n🔐 Certificado:")
print(f"   ID: {certificado.id}")
print(f"   Arquivo: {certificado.arquivo_path}")

# Descriptografar senha
try:
    cert_manager = CertificateManager()
    senha_descriptografada = cert_manager.decrypt_password(certificado.senha_encrypted)
    print(f"   Senha: ✅ Descriptografada com sucesso")
except Exception as e:
    print(f"   Senha: ❌ Erro ao descriptografar: {e}")
    exit()

# Criar cliente eSocial
client = ESocialClient(ambiente='homologacao')

print(f"\n🔍 Consultando protocolo {record.protocolo}...")
print(f"   URL: {client.urls['consulta']}")

# Buscar XML original
xml_files = [f for f in os.listdir('Repositorio_XML') if record.cpfTrab in f and record.processo.replace('/', '-').replace('.', '-') in f and '_ASSINADO.xml' in f]
if not xml_files:
    print(f"   ⚠️  XML original não encontrado, usando path genérico")
    xml_original_path = f"Repositorio_XML/S2501_{record.cpfTrab}_{record.processo}.xml"
else:
    xml_original_path = f"Repositorio_XML/{xml_files[-1]}"
    print(f"   📄 XML original: {xml_files[-1]}")

# Fazer consulta
resultado = client.consultar_e_baixar_s5501(
    protocolo=record.protocolo,
    xml_original_path=xml_original_path,
    cert_path=certificado.arquivo_path,
    cert_password=senha_descriptografada
)

print(f"\n📊 Resultado da consulta:")
print(f"   Sucesso: {resultado.get('sucesso')}")
if resultado.get('sucesso'):
    print(f"   Mensagem: {resultado.get('mensagem')}")
    print(f"   Arquivo S-5501: {resultado.get('s5501_path')}")
else:
    print(f"   Erro: {resultado.get('erro')}")
    print(f"   Processando: {resultado.get('processando')}")
    print(f"   Mensagem: {resultado.get('mensagem')}")
    print(f"   Detalhes: {resultado.get('detalhes')}")
    if resultado.get('response_xml'):
        print(f"\n   📝 XML de resposta (primeiros 1000 caracteres):")
        print(f"   {resultado['response_xml'][:1000]}")

db.close()
print("\n✅ Teste concluído")
