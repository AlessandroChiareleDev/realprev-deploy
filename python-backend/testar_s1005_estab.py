"""
Envio S-1005 (Tabela de Estabelecimentos) - Produção Restrita
Registra o estabelecimento 05969071000110 para APPA SERVICOS
"""
import sys, os, json, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lxml import etree
from datetime import datetime
import pytz
from esocial.xml_signer import XMLSignatureManager
from esocial.esocial_client import ESocialClient
from esocial.certificate_manager import CertificateManager
import sqlite3

CNPJ_BASE = "05969071"
CNPJ_FULL = "05969071000110"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')
CPF_TRANSMISSOR = "09332337870"
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtTabEstab/v_S_01_03_00"

print("\n" + "="*80)
print("ENVIO S-1005 (TABELA ESTABELECIMENTOS) - PRODUÇÃO RESTRITA")
print(f"Estabelecimento: {CNPJ_FULL}")
print("="*80)

# === 1. GERAR XML S-1005 ===
root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtTabEstab", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "tpAmb").text = "2"  # Produção Restrita
etree.SubElement(ide_evento, "procEmi").text = "1"
etree.SubElement(ide_evento, "verProc").text = "1.0"

# ideEmpregador
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "1"
etree.SubElement(ide_emp, "nrInsc").text = CNPJ_BASE  # 8 dígitos

# infoEstab/inclusao
info_estab = etree.SubElement(evt, "infoEstab")
inclusao = etree.SubElement(info_estab, "inclusao")

# ideEstab (PRIMEIRO) com iniValid DENTRO
ide_estab_elem = etree.SubElement(inclusao, "ideEstab")
etree.SubElement(ide_estab_elem, "tpInsc").text = "1"
etree.SubElement(ide_estab_elem, "nrInsc").text = CNPJ_FULL  # 14 dígitos
etree.SubElement(ide_estab_elem, "iniValid").text = "2018-01"

# dadosEstab (vem logo após ideEstab, sem idePeriodo separado)
dados_estab = etree.SubElement(inclusao, "dadosEstab")
etree.SubElement(dados_estab, "cnaePrep").text = "4711301"  # Comércio varejista

# aliqGilrat - OMITIDO: deixar eSocial usar valores padrão da legislação
# aliq = etree.SubElement(dados_estab, "aliqGilrat")
# etree.SubElement(aliq, "aliqRat").text = "1"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s1005_estab.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-1005 gerado - ID: {evento_id}")

# === 2. ASSINAR ===
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s1005_estab.xml", cert_path, senha)
print(f"[2] XML assinado: {signed_path}")

# === 3. ENVIAR ===
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='1',  # Grupo 1 = Tabelas
    tp_insc_empregador='1',
    nr_insc_empregador=CNPJ_BASE,
    tp_insc_transmissor='2',
    nr_insc_transmissor=CPF_TRANSMISSOR
)

print(f"\n[3] RESULTADO ENVIO:")
print(json.dumps(resultado, indent=2, ensure_ascii=False))

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO ***")
    sys.exit(1)

# === 4. CONSULTAR ===
print(f"\n[4] Aguardando 10s...")
time.sleep(10)

res = client.consultar_lote(protocolo, cert_path, senha)
print(json.dumps(res, indent=2, ensure_ascii=False))

if res.get('sucesso'):
    print(f"\n✅ S-1005 ACEITA! Recibo: {res.get('recibo')}")
else:
    ocorrencias = res.get('ocorrencias', [])
    print(f"\n❌ S-1005 REJEITADA!")
    for oc in ocorrencias:
        print(f"   {oc}")
