"""
Testa geração de XML com retificação e número de recibo
"""
from esocial.xml_generator import generate_s2501_xml
from database import SessionLocal
import re

db = SessionLocal()

# Gerar XML de retificação
xml, info = generate_s2501_xml(
    '80804799253', 
    '0000389-04.2025.5.08.0117', 
    db, 
    ind_retif="2",
    nr_recibo="1.1.202601.0000000012524419561"
)

db.close()

# Extrair campos relevantes do XML
import xml.etree.ElementTree as ET
root = ET.fromstring(xml)

# Namespace
ns = {'': 'http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00'}

ind_retif = root.find('.//{http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00}indRetif')
nr_recibo_elem = root.find('.//{http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00}nrRecibo')

print("="*60)
print("TESTE DE RETIFICAÇÃO")
print("="*60)
print(f"indRetif: {ind_retif.text if ind_retif is not None else 'NÃO ENCONTRADO'}")
print(f"nrRecibo: {nr_recibo_elem.text if nr_recibo_elem is not None else 'NÃO ENCONTRADO'}")
print("="*60)

# Mostrar trecho do XML
inicio_xml = xml[:800]
print("\nInício do XML gerado:")
print(inicio_xml)
print("\n" + "="*60)

if ind_retif is not None and ind_retif.text == "2":
    if nr_recibo_elem is not None and nr_recibo_elem.text:
        print("✅ SUCESSO: Retificação com número de recibo!")
    else:
        print("❌ ERRO: Retificação sem número de recibo!")
else:
    print("❌ ERRO: IndRetif não é 2!")
