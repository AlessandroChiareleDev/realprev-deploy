"""
Teste COMPLETO S-1000 - Envio para eSocial Produção Restrita
Verifica se S-2500 precisa de S-1000 cadastrado
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lxml import etree
from datetime import datetime
import pytz
from esocial.xml_signer import XMLSignatureManager
from esocial.esocial_client import ESocialClient
from esocial.certificate_manager import CertificateManager
import asyncio
import sqlite3

print("\n" + "="*80)
print("TESTE COMPLETO S-1000 - INFORMAÇÕES DO EMPREGADOR")
print("="*80)
print()
print("CNPJ: 33.890.542/0001-36 (REAL)")
print("Ambiente: PRODUÇÃO RESTRITA (tpAmb=2)")
print("Objetivo: Verificar se é pré-requisito para S-2500")
print()
print("="*80)
print()

# Dados do S-1000
CNPJ = "33890542000136"
CPF_RESPONSAVEL = "09332337870"

# 1. GERAR XML S-1000
print("📝 PASSO 1: Gerando XML S-1000...")
print("="*80)
print()

# Namespace S-1000
NAMESPACE_S1000 = "http://www.esocial.gov.br/schema/evt/evtInfoEmpregador/v_S_01_03_00"

# Criar XML
root = etree.Element("eSocial", nsmap={None: NAMESPACE_S1000})

# ID do evento - REGRA_VALIDA_ID_EVENTO: ID{tpInsc(1)}{nrInsc(14)}{YYYYMMDDHHMMSS(14)}{seq(5)} = 36 chars
import random
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ}{timestamp}{seq}"

evt = etree.SubElement(root, "evtInfoEmpregador", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "tpAmb").text = "2"  # Produção Restrita
etree.SubElement(ide_evento, "procEmi").text = "1"  # Aplicação do empregador
etree.SubElement(ide_evento, "verProc").text = "1.0"

# ideEmpregador
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "1"
etree.SubElement(ide_emp, "nrInsc").text = CNPJ

# infoEmpregador > inclusao (OBRIGATÓRIO wrapper)
info_emp = etree.SubElement(evt, "infoEmpregador")
inclusao = etree.SubElement(info_emp, "inclusao")

# idePeriodo dentro de inclusao
ide_periodo = etree.SubElement(inclusao, "idePeriodo")
etree.SubElement(ide_periodo, "iniValid").text = "2023-01"

# infoCadastro dentro de inclusao (ORDEM XSD v_S_01_03_00: classTrib, indCoop, indConstr, indDesFolha, indOptRegEletron)
info_cadastro = etree.SubElement(inclusao, "infoCadastro")
etree.SubElement(info_cadastro, "classTrib").text = "99"
etree.SubElement(info_cadastro, "indCoop").text = "0"
etree.SubElement(info_cadastro, "indConstr").text = "0"
etree.SubElement(info_cadastro, "indDesFolha").text = "0"
etree.SubElement(info_cadastro, "indOptRegEletron").text = "0"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')

# Salvar XML não assinado
os.makedirs("debug", exist_ok=True)
with open("debug/s1000_nao_assinado.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)

print("✅ XML gerado!")
print(f"📁 Salvo: debug/s1000_nao_assinado.xml")
print(f"🆔 ID: {evento_id}")
print()

# 2. ASSINAR XML
print("="*80)
print("🔐 PASSO 2: Assinando XML...")
print("="*80)
print()

try:
    # Buscar certificado do banco de dados
    conn = sqlite3.connect('s2501.db')
    c = conn.cursor()
    c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
    row = c.fetchone()
    conn.close()
    
    if not row:
        raise Exception("Nenhum certificado ativo encontrado no banco!")
    
    cert_rel_path = row[0]  # ex: certificados/cert_None_5514E3FA72D29DA3.pfx
    senha_encrypted = row[1]
    cert_full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cert_rel_path)
    senha = CertificateManager.decrypt_password(senha_encrypted)
    
    print(f"📜 Certificado: {cert_full_path}")
    print(f"🔑 Senha descriptografada: {'*' * len(senha)}")
    
    # Salvar temporariamente para assinar
    temp_path = "debug/s1000_temp.xml"
    with open(temp_path, "w", encoding="utf-8") as f:
        f.write(xml_string)
    
    # Assinar
    signed_path = XMLSignatureManager.sign_xml(
        xml_path=temp_path,
        cert_path=cert_full_path,
        cert_password=senha
    )
    
    # Ler XML assinado
    with open(signed_path, "r", encoding="utf-8") as f:
        xml_assinado = f.read()
    
    with open("debug/s1000_assinado.xml", "w", encoding="utf-8") as f:
        f.write(xml_assinado)
    
    print("✅ XML assinado com sucesso!")
    print("📁 Salvo: debug/s1000_assinado.xml")
    print()
except Exception as e:
    print(f"❌ Erro ao assinar: {e}")
    print()
    print("⚠️  Continuando sem assinatura para teste estrutural...")
    xml_assinado = xml_string

# 3. ENVIAR PARA ESOCIAL
print("="*80)
print("🚀 PASSO 3: Enviando para eSocial...")
print("="*80)
print()

def enviar_s1000():
    client = ESocialClient()
    
    # Buscar certificado do banco
    conn = sqlite3.connect('s2501.db')
    c = conn.cursor()
    c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
    row = c.fetchone()
    conn.close()
    
    cert_rel_path = row[0]
    senha_encrypted = row[1]
    cert_full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cert_rel_path)
    senha = CertificateManager.decrypt_password(senha_encrypted)
    
    # Path do XML (assinado ou não)
    xml_path = "debug/s1000_assinado.xml" if os.path.exists("debug/s1000_assinado.xml") else "debug/s1000_nao_assinado.xml"
    
    print(f"📄 Usando XML: {xml_path}")
    print()
    
    try:
        resultado = client.enviar_lote(
            xml_assinado_path=xml_path,
            cert_path=cert_full_path,
            cert_password=senha,
            grupo='1',  # Grupo 1 para Eventos de Tabela (S-1000)
            tp_insc_empregador='1',
            nr_insc_empregador=CNPJ,
            tp_insc_transmissor='2',
            nr_insc_transmissor=CPF_RESPONSAVEL
        )
        
        print("📊 RESULTADO DO ENVIO:")
        print("="*80)
        print()
        
        import json
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
        print()
        
        if resultado.get("success"):
            print("✅ S-1000 ENVIADO COM SUCESSO!")
            print()
        else:
            print("❌ ERRO NO ENVIO:")
            print(resultado.get("message"))
            
    except Exception as e:
        print(f"❌ EXCEÇÃO: {e}")
        import traceback
        traceback.print_exc()

# Executar
print("🔄 Iniciando envio...")
print()

try:
    enviar_s1000()  # Sem asyncio.run
except Exception as e:
    print(f"❌ Erro fatal: {e}")
    import traceback
    traceback.print_exc()

print()
print("="*80)
print("FIM DO TESTE S-1000")
print("="*80)
print()
