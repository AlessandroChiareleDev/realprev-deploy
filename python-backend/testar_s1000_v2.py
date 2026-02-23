"""
Teste S-1000 v2 - Envio + Consulta completa (mostra resultado real do EVENTO)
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
CNPJ_BASE = "05969071"  # 8 primeiros dígitos (obrigatório p/ empregadores não-públicos)
CNPJ_ID = CNPJ_BASE.ljust(14, '0')  # Zero-padded a 14 posições para o ID do evento
CPF_RESPONSAVEL = "09332337870"
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtInfoEmpregador/v_S_01_03_00"

print("\n" + "="*80)
print("TESTE S-1000 v2 - ENVIO + CONSULTA COMPLETA")
print("="*80)

# === 1. GERAR XML ===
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
inclusao = etree.SubElement(info_emp, "inclusao")
ide_periodo = etree.SubElement(inclusao, "idePeriodo")
etree.SubElement(ide_periodo, "iniValid").text = "2023-01"

info_cadastro = etree.SubElement(inclusao, "infoCadastro")
etree.SubElement(info_cadastro, "classTrib").text = "99"
etree.SubElement(info_cadastro, "indCoop").text = "0"
etree.SubElement(info_cadastro, "indConstr").text = "0"
etree.SubElement(info_cadastro, "indDesFolha").text = "0"
etree.SubElement(info_cadastro, "indOptRegEletron").text = "0"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s1000_v2.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML gerado - ID: {evento_id}")

# === 2. ASSINAR ===
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s1000_v2.xml", cert_path, senha)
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
    print("\n*** SEM PROTOCOLO - Envio falhou no transporte ***")
    sys.exit(1)

print(f"\nProtocolo: {protocolo}")

# === 4. CONSULTAR (aguardar processamento) ===
print(f"\n[4] Aguardando 8s para processar...")
time.sleep(8)

print("[4] Consultando resultado do processamento...")
consulta = client.consultar_lote(
    protocolo=protocolo,
    cert_path=cert_path,
    cert_password=senha
)

print(f"\n{'='*80}")
print("RESULTADO DA CONSULTA:")
print(f"{'='*80}")

# Mostrar resultado parseado
print(f"  Sucesso: {consulta.get('sucesso')}")
print(f"  Codigo Lote: {consulta.get('codigo_lote')}")
print(f"  Desc Lote: {consulta.get('descricao_lote')}")
print(f"  Codigo Evento: {consulta.get('codigo_evento')}")
print(f"  Desc Evento: {consulta.get('descricao_evento')}")
print(f"  Codigo Final: {consulta.get('codigo_resposta')}")
print(f"  Descricao Final: {consulta.get('descricao')}")
print(f"  Recibos: {consulta.get('recibos')}")
print(f"  Ocorrencias: {consulta.get('ocorrencias')}")

# Salvar XML de resposta completo
xml_resp = consulta.get('xml_resposta', '')
if xml_resp:
    resp_file = f"debug/s1000_v2_resposta_{protocolo[-5:]}.xml"
    with open(resp_file, "w", encoding="utf-8") as f:
        f.write(xml_resp)
    print(f"\n  XML resposta salvo: {resp_file}")

# Veredicto
print(f"\n{'='*80}")
if consulta.get('sucesso'):
    print("*** S-1000 ACEITO COM SUCESSO! ***")
elif consulta.get('codigo_evento') == '411':
    print("*** ERRO 411 - PROCURAÇÃO/ASSINANTE INVÁLIDO ***")
    print("A procuração WebService NÃO cobre Eventos de Tabela (grupo 1)")
    print("Portal 'Geral' ≠ WebService Grupo 1")
elif consulta.get('codigo_evento'):
    print(f"*** ERRO {consulta.get('codigo_evento')} NO EVENTO ***")
else:
    print("*** RESULTADO INDETERMINADO ***")
print(f"{'='*80}\n")
