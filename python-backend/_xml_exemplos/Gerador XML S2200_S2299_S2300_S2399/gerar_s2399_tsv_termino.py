"""
Gerador e Enviador S-2399 (Término de TSVE — Trabalhador Sem Vínculo de Emprego)
================================================================================
Encerra registro TSVE no RET do eSocial.
Pré-requisito: S-2300 aceito para o trabalhador (matrícula TSVE existente no RET).

ATENÇÃO: Se dtTerm < data obrigatoriedade do eSocial para o empregador,
o eSocial pode rejeitar (erros 174/1262). Nesse caso, considerar não enviar
o S-2399 se o contrato é anterior à obrigatoriedade.

Uso: Editar a seção DADOS DO TÉRMINO abaixo e rodar:
  cd python-backend
  py _xml_exemplos/Gerador XML S2200_S2299_S2300_S2399/gerar_s2399_tsv_termino.py
"""
import sys, os, json, time, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from lxml import etree
from datetime import datetime
import pytz
from esocial.xml_signer import XMLSignatureManager
from esocial.esocial_client import ESocialClient
from esocial.certificate_manager import CertificateManager
import sqlite3

# ╔══════════════════════════════════════════════════════════════════╗
# ║              CONFIGURAÇÃO DO EMPREGADOR / TRANSMISSOR           ║
# ╚══════════════════════════════════════════════════════════════════╝
CNPJ_BASE = "05969071"
CNPJ_FULL = "05969071000110"
CPF_TRANSMISSOR = "09332337870"
TP_AMB = "2"                          # 1=Produção, 2=Produção Restrita

# ╔══════════════════════════════════════════════════════════════════╗
# ║                   DADOS DO TÉRMINO TSVE                         ║
# ║  >>> EDITAR AQUI PARA CADA NOVO ENVIO <<<                      ║
# ╚══════════════════════════════════════════════════════════════════╝
CPF_TRAB = "11634750845"              # CPF do trabalhador
MATRICULA = "TSVE5020323"             # Matrícula TSVE existente no RET (do S-2300)

# Término
DT_TERM = "2017-10-31"               # Data do término (YYYY-MM-DD)
MOT_DESLIG = "07"                     # Motivo (tabela 19 eSocial - TSVEs usam códigos diferentes):
                                      # Para TSVE, usar motivos compatíveis com a categoria.
                                      # Exemplos:
                                      # 07 = Rescisão por justa causa
                                      # 33 = Rescisão por culpa recíproca
                                      # 06 = Término normal do contrato TSVE

# Dados do processo trabalhista (se o término for por decisão judicial)
NR_PROC_TRAB = ""                     # Número do processo (20 dígitos, sem pontos)

# Verbas rescisórias (geralmente vazio para TSVE)
VERBAS_RESCISORIAS = []

# ╔══════════════════════════════════════════════════════════════════╗
# ║                  GERAÇÃO DO XML S-2399                          ║
# ╚══════════════════════════════════════════════════════════════════╝
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtTSVTermino/v_S_01_03_00"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')

print("\n" + "=" * 80)
print("ENVIO S-2399 (TÉRMINO TSVE) — PRODUÇÃO RESTRITA")
print(f"Trabalhador CPF: {CPF_TRAB} | Matrícula: {MATRICULA}")
print(f"Data Término: {DT_TERM} | Motivo: {MOT_DESLIG}")
print("=" * 80)

root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtTSVTermino", Id=evento_id)

# ideEvento
ide = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide, "indRetif").text = "1"
etree.SubElement(ide, "tpAmb").text = TP_AMB
etree.SubElement(ide, "procEmi").text = "1"
etree.SubElement(ide, "verProc").text = "1.0"

# ideEmpregador
emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(emp, "tpInsc").text = "1"
etree.SubElement(emp, "nrInsc").text = CNPJ_BASE

# ideTrabSemVinculo
ide_trab = etree.SubElement(evt, "ideTrabSemVinculo")
etree.SubElement(ide_trab, "cpfTrab").text = CPF_TRAB
etree.SubElement(ide_trab, "matricula").text = MATRICULA

# infoTSVTermino
info_term = etree.SubElement(evt, "infoTSVTermino")
etree.SubElement(info_term, "dtTerm").text = DT_TERM
etree.SubElement(info_term, "mtvDesligTSV").text = MOT_DESLIG

if NR_PROC_TRAB:
    etree.SubElement(info_term, "nrProcTrab").text = NR_PROC_TRAB

# Verbas rescisórias (se houver — incomum para TSVE)
if VERBAS_RESCISORIAS:
    verbas = etree.SubElement(info_term, "verbasResc")
    dmDev = etree.SubElement(verbas, "dmDev")
    etree.SubElement(dmDev, "ideDmDev").text = "1"
    for vr in VERBAS_RESCISORIAS:
        ide_estab_lot = etree.SubElement(dmDev, "ideEstabLot")
        etree.SubElement(ide_estab_lot, "tpInsc").text = "1"
        etree.SubElement(ide_estab_lot, "nrInsc").text = CNPJ_FULL
        etree.SubElement(ide_estab_lot, "codLotacao").text = "1"
        det_verbas = etree.SubElement(ide_estab_lot, "detVerbas")
        etree.SubElement(det_verbas, "codRubr").text = vr.get("codRubr", "")
        etree.SubElement(det_verbas, "ideTabRubr").text = vr.get("ideTabRubr", "")
        etree.SubElement(det_verbas, "vrRubr").text = vr.get("vrRubr", "0.00")

# Salvar XML
xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
debug_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'debug')
os.makedirs(debug_dir, exist_ok=True)
xml_path = os.path.join(debug_dir, "s2399_tsv_termino.xml")
with open(xml_path, "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-2399 gerado — ID: {evento_id}")
print(f"    Salvo: {xml_path}")

# ╔══════════════════════════════════════════════════════════════════╗
# ║              ASSINAR → ENVIAR → CONSULTAR                      ║
# ╚══════════════════════════════════════════════════════════════════╝
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 's2501.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

if not row:
    print("*** ERRO: Nenhum certificado ativo no banco! ***")
    sys.exit(1)

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', row[0])
senha = CertificateManager.decrypt_password(row[1])

print("\n[2] Assinando XML...")
signed_path = XMLSignatureManager.sign_xml(xml_path, cert_path, senha)
print(f"    Assinado: {signed_path}")

print("\n[3] Enviando para eSocial...")
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='2',
    tp_insc_empregador='1',
    nr_insc_empregador=CNPJ_BASE,
    tp_insc_transmissor='2',
    nr_insc_transmissor=CPF_TRANSMISSOR
)
print(json.dumps(resultado, indent=2, ensure_ascii=False))

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO — Envio falhou ***")
    sys.exit(1)

print(f"\n    Protocolo: {protocolo}")
print(f"\n[4] Aguardando 12s...")
time.sleep(12)

print("    Consultando resultado...")
consulta = client.consultar_lote(protocolo=protocolo, cert_path=cert_path, cert_password=senha)
print(json.dumps(consulta, indent=2, ensure_ascii=False))

if consulta.get('sucesso'):
    recibo = consulta.get('recibo')
    print(f"\n✅ S-2399 ACEITO! Recibo: {recibo}")
    print(f"   TSVE '{MATRICULA}' encerrado em {DT_TERM}")
else:
    ocorrencias = consulta.get('ocorrencias_estruturadas') or consulta.get('ocorrencias', [])
    print(f"\n❌ S-2399 REJEITADO!")
    for oc in ocorrencias:
        print(f"   Código {oc.get('codigo')}: {oc.get('descricao', oc.get('mensagem', ''))}")
    print(f"\n⚠️  DICA: Se o erro for 174/1262 (data anterior à obrigatoriedade),")
    print(f"   o S-2399 não é necessário — o S-2300 com cadIni=S já cobre.")
