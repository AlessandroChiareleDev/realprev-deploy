"""
S-1000 ALTERAÇÃO - Retroagir iniValid de 2023-01 para 2017-01
Para cobrir período do S-2500 que referencia perRef=2017-10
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

CNPJ = "05969071000110"
CNPJ_BASE = "05969071"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')
CPF_RESPONSAVEL = "09332337870"
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtInfoEmpregador/v_S_01_03_00"

print("\n" + "="*80)
print("S-1000 ALTERAÇÃO - Retroagir iniValid para 2018-01")
print("="*80)

# === 1. GERAR XML DE ALTERAÇÃO ===
root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtInfoEmpregador", Id=evento_id)

ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "tpAmb").text = "2"
etree.SubElement(ide_evento, "procEmi").text = "1"
etree.SubElement(ide_evento, "verProc").text = "1.0"

ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "1"
etree.SubElement(ide_emp, "nrInsc").text = CNPJ_BASE

info_emp = etree.SubElement(evt, "infoEmpregador")

# ALTERAÇÃO (não inclusão!)
alteracao = etree.SubElement(info_emp, "alteracao")

# idePeriodo com a validade ATUAL (que queremos alterar)
ide_periodo = etree.SubElement(alteracao, "idePeriodo")
etree.SubElement(ide_periodo, "iniValid").text = "2023-01"

# Dados cadastrais (mantém os mesmos)
info_cadastro = etree.SubElement(alteracao, "infoCadastro")
etree.SubElement(info_cadastro, "classTrib").text = "99"
etree.SubElement(info_cadastro, "indCoop").text = "0"
etree.SubElement(info_cadastro, "indConstr").text = "0"
etree.SubElement(info_cadastro, "indDesFolha").text = "0"
etree.SubElement(info_cadastro, "indOptRegEletron").text = "0"

# NOVA VALIDADE - retroagir para 2018-01 (limite obrigatório eSocial)
nova_validade = etree.SubElement(alteracao, "novaValidade")
etree.SubElement(nova_validade, "iniValid").text = "2018-01"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s1000_alteracao.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML ALTERAÇÃO gerado - ID: {evento_id}")
print(f"    Alterando iniValid: 2023-01 → 2018-01")

# === 2. ASSINAR ===
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s1000_alteracao.xml", cert_path, senha)
print(f"[2] XML assinado: {signed_path}")

# === 3. ENVIAR ===
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='1',
    tp_insc_empregador='1',
    nr_insc_empregador=CNPJ_BASE,
    tp_insc_transmissor='2',
    nr_insc_transmissor=CPF_RESPONSAVEL
)

print(f"\n[3] RESULTADO ENVIO:")
print(json.dumps(resultado, indent=2, ensure_ascii=False))

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO - Envio falhou ***")
    sys.exit(1)

print(f"\nProtocolo: {protocolo}")

# === 4. CONSULTAR ===
print(f"\n[4] Aguardando 8s para processar...")
time.sleep(8)

print("[4] Consultando resultado...")
consulta = client.consultar_lote(
    protocolo=protocolo,
    cert_path=cert_path,
    cert_password=senha
)

print(f"\n{'='*80}")
print("RESULTADO DA CONSULTA:")
print(f"{'='*80}")
print(f"  Sucesso: {consulta.get('sucesso')}")
print(f"  Codigo Lote: {consulta.get('codigo_lote')}")
print(f"  Desc Lote: {consulta.get('descricao_lote')}")
print(f"  Codigo Evento: {consulta.get('codigo_evento')}")
print(f"  Desc Evento: {consulta.get('descricao_evento')}")
print(f"  Recibos: {consulta.get('recibos')}")
print(f"  Ocorrencias: {consulta.get('ocorrencias')}")

xml_resp = consulta.get('xml_resposta', '')
if xml_resp:
    resp_file = f"debug/s1000_alteracao_resposta.xml"
    with open(resp_file, "w", encoding="utf-8") as f:
        f.write(xml_resp)
    print(f"\n  XML resposta salvo: {resp_file}")

print(f"\n{'='*80}")
if consulta.get('sucesso'):
    print("*** S-1000 ALTERAÇÃO ACEITA! iniValid agora é 2018-01 ***")
else:
    print(f"*** ERRO {consulta.get('codigo_evento')} ***")
print(f"{'='*80}\n")
