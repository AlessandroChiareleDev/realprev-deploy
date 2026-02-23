"""
Teste S-2500 com CPF da CYNTHIA como empregadora
S-1000 CPF já foi aceito (recibo 1.2.0000000000301857423)
Agora testamos se S-2500 é processado corretamente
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

CPF_EMP = "09332337870"      # CYNTHIA como empregadora
CPF_EMP_14 = CPF_EMP + "000" # Para ID do evento
CPF_TRAB = "89259378249"     # Trabalhador (mesmo do draft 3)
CAEPF_EMP = CPF_EMP[:9] + "00000"  # CAEPF doméstico: 9 dígitos CPF + 5 zeros = 14 chars
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00"

print("\n" + "="*80)
print("TESTE S-2500 COM CPF COMO EMPREGADOR")
print(f"Empregador CPF: {CPF_EMP} (CYNTHIA)")
print(f"Trabalhador CPF: {CPF_TRAB}")
print("="*80)

# === 1. GERAR XML S-2500 ===
root = etree.Element("eSocial", nsmap={None: NAMESPACE})

timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID2{CPF_EMP_14}{timestamp}{seq}"
print(f"\n[1] Evento ID: {evento_id} (len={len(evento_id)})")

evt = etree.SubElement(root, "evtProcTrab", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "indRetif").text = "1"
etree.SubElement(ide_evento, "tpAmb").text = "2"
etree.SubElement(ide_evento, "procEmi").text = "1"
etree.SubElement(ide_evento, "verProc").text = "1.0"

# ideEmpregador - CPF (PF)
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "2"
etree.SubElement(ide_emp, "nrInsc").text = CPF_EMP

# infoProcesso
info_proc = etree.SubElement(evt, "infoProcesso")
etree.SubElement(info_proc, "origem").text = "1"  # Justiça do Trabalho
etree.SubElement(info_proc, "nrProcTrab").text = "00007551020255080128"

dados_compl = etree.SubElement(info_proc, "dadosCompl")
info_proc_jud = etree.SubElement(dados_compl, "infoProcJud")
etree.SubElement(info_proc_jud, "dtSent").text = "2025-10-09"
etree.SubElement(info_proc_jud, "ufVara").text = "PA"
etree.SubElement(info_proc_jud, "codMunic").text = "1504208"
etree.SubElement(info_proc_jud, "idVara").text = "3"

# ideTrab
ide_trab = etree.SubElement(evt, "ideTrab")
etree.SubElement(ide_trab, "cpfTrab").text = CPF_TRAB

# infoContr
info_contr = etree.SubElement(ide_trab, "infoContr")
etree.SubElement(info_contr, "tpContr").text = "1"
etree.SubElement(info_contr, "indContr").text = "S"
etree.SubElement(info_contr, "indReint").text = "N"
etree.SubElement(info_contr, "indCateg").text = "N"
etree.SubElement(info_contr, "indNatAtiv").text = "N"
etree.SubElement(info_contr, "indMotDeslig").text = "N"
etree.SubElement(info_contr, "matricula").text = "CYNTHIA001"

# ideEstab - Para empregador doméstico (CPF): tpInsc=3 (CAEPF), nrInsc=CPF[:9]+00000
ide_estab = etree.SubElement(info_contr, "ideEstab")
etree.SubElement(ide_estab, "tpInsc").text = "3"   # CAEPF (obrigatório para empregador PF)
etree.SubElement(ide_estab, "nrInsc").text = CAEPF_EMP  # 09332337800000

# infoVlr com 2 períodos simples (mínimo para teste)
info_vlr = etree.SubElement(ide_estab, "infoVlr")
etree.SubElement(info_vlr, "compIni").text = "2024-01"
etree.SubElement(info_vlr, "compFim").text = "2024-02"
etree.SubElement(info_vlr, "indReperc").text = "1"

for per in ["2024-01", "2024-02"]:
    ide_periodo = etree.SubElement(info_vlr, "idePeriodo")
    etree.SubElement(ide_periodo, "perRef").text = per
    base_calc = etree.SubElement(ide_periodo, "baseCalculo")
    etree.SubElement(base_calc, "vrBcCpMensal").text = "196.09"
    info_ag = etree.SubElement(base_calc, "infoAgNocivo")
    etree.SubElement(info_ag, "grauExp").text = "1"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s2500_cpf_teste.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print("[1] XML S-2500 gerado")

# === 2. ASSINAR ===
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s2500_cpf_teste.xml", cert_path, senha)
print(f"[2] XML assinado: {signed_path}")

# === 3. ENVIAR (grupo=2, empregador=CPF, transmissor=CPF) ===
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='2',  # Grupo 2 = Eventos Não Periódicos
    tp_insc_empregador='2',
    nr_insc_empregador=CPF_EMP,
    tp_insc_transmissor='2',
    nr_insc_transmissor=CPF_EMP
)

print(f"\n[3] RESULTADO ENVIO:")
print(f"  Sucesso: {resultado.get('sucesso')}")
print(f"  Codigo: {resultado.get('codigo_resposta')}")
print(f"  Descricao: {resultado.get('descricao')}")

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO ***")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    sys.exit(1)

print(f"  Protocolo: {protocolo}")

# === 4. CONSULTAR ===
print(f"\n[4] Aguardando 8s...")
time.sleep(8)

consulta = client.consultar_lote(protocolo=protocolo, cert_path=cert_path, cert_password=senha)

print(f"\n{'='*80}")
print("RESULTADO FINAL S-2500:")
print(f"{'='*80}")
print(f"  Sucesso: {consulta.get('sucesso')}")
print(f"  Lote:   {consulta.get('codigo_lote')} - {consulta.get('descricao_lote')}")
print(f"  Evento: {consulta.get('codigo_evento')} - {consulta.get('descricao_evento')}")
print(f"  Recibo: {consulta.get('recibos')}")
print(f"  Ocorr:  {consulta.get('ocorrencias')}")

xml_resp = consulta.get('xml_resposta', '')
if xml_resp:
    with open("debug/s2500_cpf_resposta.xml", "w", encoding="utf-8") as f:
        f.write(xml_resp)

print(f"\n{'='*80}")
if consulta.get('sucesso'):
    print("SUCESSO TOTAL! S-2500 com CPF processado!")
    print("O sistema eSocial está 100% funcional para CPF")
elif consulta.get('codigo_evento') == '130':
    print("ERRO 130 - S-1000 não encontrado (possível delay)")
elif consulta.get('codigo_evento') == '411':
    print("ERRO 411 - Procuração (não deveria acontecer com CPF próprio)")
else:
    cod = consulta.get('codigo_evento') or consulta.get('codigo_resposta')
    desc = consulta.get('descricao_evento') or consulta.get('descricao')
    print(f"ERRO {cod}: {desc}")
print(f"{'='*80}\n")
