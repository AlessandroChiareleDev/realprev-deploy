"""
Gerador e Enviador S-2299 (Desligamento CLT)
=============================================
Encerra vínculo empregatício de trabalhador CLT no RET do eSocial.
Pré-requisito: S-2200 aceito para o trabalhador (matrícula existente no RET).

Uso: Editar a seção DADOS DO DESLIGAMENTO abaixo e rodar:
  cd python-backend
  py _xml_exemplos/Gerador XML S2200_S2299_S2300_S2399/gerar_s2299_desligamento.py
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
# ║                 DADOS DO DESLIGAMENTO                           ║
# ║  >>> EDITAR AQUI PARA CADA NOVO ENVIO <<<                      ║
# ╚══════════════════════════════════════════════════════════════════╝
CPF_TRAB = "52495005870"              # CPF do trabalhador
MATRICULA = "PROC5020221"             # Matrícula existente no RET (do S-2200)

# Desligamento
DT_DESLIG = "2024-12-31"             # Data do desligamento (YYYY-MM-DD)
MOT_DESLIG = "02"                     # Motivo do desligamento (tabela 19 eSocial):
                                      # 02=Rescisão sem justa causa pelo empregador
                                      # 07=Rescisão por justa causa pelo empregador
                                      # 10=Pedido de demissão
                                      # 11=Rescisão por acordo (art. 484-A)
                                      # 33=Rescisão por culpa recíproca
                                      # 34=Extinção de contrato por prazo determinado
DT_AVPRV = ""                         # Data do aviso prévio (YYYY-MM-DD, opcional)
IND_PAGTO_API = "1"                   # 1=Na data do desligamento, 2=10 dias após, 3=Dia imediato
IND_CUMPR_PARC = "0"                  # 0=Não, 1=Cumprimento parcial, 2=Cumprimento total, 3=Novo pedido

# Verbas rescisórias (opcional — adicionar conforme necessidade)
# Formato: lista de dicts com rubrica, idTabRubr, qtdRubr, fatorRubr, vrUnit, vrRubr
VERBAS_RESCISORIAS = []  # Ex: [{"codRubr":"1000","ideTabRubr":"T001","vrRubr":"5000.00"}]

# Processo trabalhista (só preencher se o desligamento for por decisão judicial)
NR_PROC_TRAB = ""                     # Número do processo (20 dígitos, sem pontos)

# ╔══════════════════════════════════════════════════════════════════╗
# ║                  GERAÇÃO DO XML S-2299                          ║
# ╚══════════════════════════════════════════════════════════════════╝
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtDeslig/v_S_01_03_00"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')

print("\n" + "=" * 80)
print("ENVIO S-2299 (DESLIGAMENTO CLT) — PRODUÇÃO RESTRITA")
print(f"Trabalhador CPF: {CPF_TRAB} | Matrícula: {MATRICULA}")
print(f"Data Desligamento: {DT_DESLIG} | Motivo: {MOT_DESLIG}")
print("=" * 80)

root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtDeslig", Id=evento_id)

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

# ideVinculo
vinculo = etree.SubElement(evt, "ideVinculo")
etree.SubElement(vinculo, "cpfTrab").text = CPF_TRAB
etree.SubElement(vinculo, "matricula").text = MATRICULA

# infoDeslig
info_deslig = etree.SubElement(evt, "infoDeslig")
etree.SubElement(info_deslig, "mtvDeslig").text = MOT_DESLIG
etree.SubElement(info_deslig, "dtDeslig").text = DT_DESLIG
etree.SubElement(info_deslig, "indPagtoAPI").text = IND_PAGTO_API

if DT_AVPRV:
    etree.SubElement(info_deslig, "dtAvPrv").text = DT_AVPRV

etree.SubElement(info_deslig, "indCumprParc").text = IND_CUMPR_PARC

if NR_PROC_TRAB:
    etree.SubElement(info_deslig, "nrProcTrab").text = NR_PROC_TRAB

# Verbas rescisórias (se houver)
if VERBAS_RESCISORIAS:
    verbas = etree.SubElement(info_deslig, "verbasResc")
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
xml_path = os.path.join(debug_dir, "s2299_desligamento.xml")
with open(xml_path, "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-2299 gerado — ID: {evento_id}")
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
    print(f"\n✅ S-2299 ACEITO! Recibo: {recibo}")
    print(f"   Matrícula '{MATRICULA}' desligada em {DT_DESLIG}")
else:
    ocorrencias = consulta.get('ocorrencias_estruturadas') or consulta.get('ocorrencias', [])
    print(f"\n❌ S-2299 REJEITADO!")
    for oc in ocorrencias:
        print(f"   Código {oc.get('codigo')}: {oc.get('descricao', oc.get('mensagem', ''))}")
