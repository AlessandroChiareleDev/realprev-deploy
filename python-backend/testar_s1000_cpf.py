"""
Teste S-1000 com CPF da CYNTHIA como empregador (Pessoa Física)
Objetivo: Confirmar que o problema é a procuração para PJ, não outro erro
Aqui ela é empregadora E transmissora (sem necessidade de procuração)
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

# CYNTHIA como empregadora (PF)
CPF = "09332337870"
# Para o ID do evento: CPF(11) + "000" = 14 chars (regra eSocial: complemento à direita)
CPF_14 = CPF + "000"  # 09332337870000
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtInfoEmpregador/v_S_01_03_00"

print("\n" + "="*80)
print("TESTE S-1000 - CPF CYNTHIA COMO EMPREGADORA (PESSOA FÍSICA)")
print(f"CPF: {CPF} | Ambiente: PRODUÇÃO RESTRITA")
print("Objetivo: Provar que o envio funciona sem procuração")
print("="*80)

# === 1. GERAR XML S-1000 para PF ===
root = etree.Element("eSocial", nsmap={None: NAMESPACE})

timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
# ID: ID{tpInsc=2}{nrInsc=CPF_14}{timestamp}{seq}
evento_id = f"ID2{CPF_14}{timestamp}{seq}"
print(f"\n[1] Evento ID: {evento_id} (len={len(evento_id)})")

evt = etree.SubElement(root, "evtInfoEmpregador", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "tpAmb").text = "2"  # Produção Restrita
etree.SubElement(ide_evento, "procEmi").text = "1"
etree.SubElement(ide_evento, "verProc").text = "1.0"

# ideEmpregador - CPF (tpInsc=2)
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "2"  # CPF
etree.SubElement(ide_emp, "nrInsc").text = CPF   # 11 dígitos

# infoEmpregador > inclusao
info_emp = etree.SubElement(evt, "infoEmpregador")
inclusao = etree.SubElement(info_emp, "inclusao")

ide_periodo = etree.SubElement(inclusao, "idePeriodo")
etree.SubElement(ide_periodo, "iniValid").text = "2023-01"

# infoCadastro - classTrib=21 (Pessoa Física, exceto doméstico)
# Para PF: NÃO preencher indCoop e indConstr (são campos de PJ)
info_cadastro = etree.SubElement(inclusao, "infoCadastro")
etree.SubElement(info_cadastro, "classTrib").text = "21"
etree.SubElement(info_cadastro, "indDesFolha").text = "0"
etree.SubElement(info_cadastro, "indOptRegEletron").text = "0"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s1000_cpf_cynthia.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"[1] XML gerado e salvo")

# === 2. ASSINAR ===
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s1000_cpf_cynthia.xml", cert_path, senha)
print(f"[2] XML assinado: {signed_path}")

# === 3. ENVIAR (empregador = transmissor = CPF CYNTHIA) ===
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='1',  # Grupo 1 = Eventos de Tabela 
    tp_insc_empregador='2',   # CPF
    nr_insc_empregador=CPF,   # 09332337870
    tp_insc_transmissor='2',  # CPF (mesmo certificado)
    nr_insc_transmissor=CPF   # 09332337870 (ela mesma)
)

print(f"\n[3] RESULTADO ENVIO:")
sucesso_envio = resultado.get('sucesso')
print(f"  Sucesso: {sucesso_envio}")
print(f"  Codigo: {resultado.get('codigo_resposta')}")
print(f"  Descricao: {resultado.get('descricao')}")

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO - Envio falhou no transporte ***")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    sys.exit(1)

print(f"  Protocolo: {protocolo}")

# === 4. CONSULTAR ===
print(f"\n[4] Aguardando 8s para processar...")
time.sleep(8)

print("[4] Consultando resultado...")
consulta = client.consultar_lote(protocolo=protocolo, cert_path=cert_path, cert_password=senha)

print(f"\n{'='*80}")
print("RESULTADO FINAL:")
print(f"{'='*80}")
print(f"  Sucesso: {consulta.get('sucesso')}")
print(f"  Lote:   {consulta.get('codigo_lote')} - {consulta.get('descricao_lote')}")
print(f"  Evento: {consulta.get('codigo_evento')} - {consulta.get('descricao_evento')}")
print(f"  Recibo: {consulta.get('recibos')}")
print(f"  Ocorr:  {consulta.get('ocorrencias')}")

# Salvar resposta
xml_resp = consulta.get('xml_resposta', '')
if xml_resp:
    with open(f"debug/s1000_cpf_resposta.xml", "w", encoding="utf-8") as f:
        f.write(xml_resp)

print(f"\n{'='*80}")
if consulta.get('sucesso'):
    print("SUCESSO! S-1000 CPF aceito!")
    print("=> Confirma: o problema do CNPJ é PROCURAÇÃO (erro 411)")
elif consulta.get('codigo_evento') == '411':
    print("ERRO 411 também com CPF! Pode ser outro problema além de procuração")
else:
    cod = consulta.get('codigo_evento') or consulta.get('codigo_resposta')
    print(f"ERRO {cod} - Analisar detalhes acima")
print(f"{'='*80}\n")
