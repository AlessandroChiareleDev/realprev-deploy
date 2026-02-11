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
import asyncio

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

# ID do evento
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
evento_id = f"ID{CNPJ}{timestamp}"

evt = etree.SubElement(root, "evtInfoEmpregador", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "tpAmb").text = "2"  # Produção Restrita
etree.SubElement(ide_evento, "procEmi").text = "3"  # Aplicação web
etree.SubElement(ide_evento, "verProc").text = "Web.Servicos"

# ideEmpregador
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "1"
etree.SubElement(ide_emp, "nrInsc").text = CNPJ

# infoEmpregador
info_emp = etree.SubElement(evt, "infoEmpregador")
etree.SubElement(info_emp, "iniValid").text = "2023-01"

# infoCadastro
info_cadastro = etree.SubElement(info_emp, "infoCadastro")
etree.SubElement(info_cadastro, "nmRazao").text = "EMPRESA TESTE ESOCIAL LTDA"
etree.SubElement(info_cadastro, "classTrib").text = "99"
etree.SubElement(info_cadastro, "natJurid").text = "2062"
etree.SubElement(info_cadastro, "indCoop").text = "0"
etree.SubElement(info_cadastro, "indConstr").text = "0"
etree.SubElement(info_cadastro, "indDesFolha").text = "0"
etree.SubElement(info_cadastro, "indOptRegEletron").text = "1"
etree.SubElement(info_cadastro, "indEntEd").text = "N"
etree.SubElement(info_cadastro, "indEtt").text = "N"

# contato
contato = etree.SubElement(info_cadastro, "contato")
etree.SubElement(contato, "nmCtt").text = "Responsavel Teste"
etree.SubElement(contato, "cpfCtt").text = CPF_RESPONSAVEL
etree.SubElement(contato, "foneFixo").text = "1140041000"
etree.SubElement(contato, "email").text = "teste@esocial.com.br"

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
    # Salvar temporariamente para assinar
    temp_path = "debug/s1000_temp.xml"
    with open(temp_path, "w", encoding="utf-8") as f:
        f.write(xml_string)
    
    # Assinar (retorna path do arquivo assinado)
    signed_path = XMLSignatureManager.sign_xml(
        xml_path=temp_path,
        cert_path=None,  # Usa certificado padrão do sistema
        cert_password=None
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
    
    # Path do XML (assinado ou não)
    xml_path = "debug/s1000_assinado.xml" if os.path.exists("debug/s1000_assinado.xml") else "debug/s1000_nao_assinado.xml"
    
    print(f"📄 Usando XML: {xml_path}")
    print()
    
    try:
        resultado = client.enviar_lote(
            xml_assinado_path=xml_path,
            cert_path=None,  # Certificado do sistema
            cert_password=None,
            grupo='1',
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
