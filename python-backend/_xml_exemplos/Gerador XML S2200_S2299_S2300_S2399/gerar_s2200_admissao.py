"""
Gerador e Enviador S-2200 (Admissão / Cadastramento Inicial)
=============================================================
Registra trabalhador CLT no RET do eSocial.
Pré-requisito para S-2500 com tpContr=1,2,3,4,5.

Uso: Editar a seção DADOS DO TRABALHADOR abaixo e rodar:
  cd python-backend
  py _xml_exemplos/Gerador XML S2200_S2299_S2300_S2399/gerar_s2200_admissao.py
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
CNPJ_BASE = "05969071"                # 8 dígitos (raiz)
CNPJ_FULL = "05969071000110"          # 14 dígitos
CPF_TRANSMISSOR = "09332337870"
TP_AMB = "2"                          # 1=Produção, 2=Produção Restrita

# ╔══════════════════════════════════════════════════════════════════╗
# ║                   DADOS DO TRABALHADOR                          ║
# ║  >>> EDITAR AQUI PARA CADA NOVO ENVIO <<<                      ║
# ╚══════════════════════════════════════════════════════════════════╝
CPF_TRAB = "52495005870"              # CPF do trabalhador (só números)
NOME_TRAB = "RAQUEL CRISTINA SANTOS"
DT_NASCTO = "1990-05-10"             # Formato YYYY-MM-DD
SEXO = "F"                            # M=Masculino, F=Feminino
RACA_COR = "2"                        # 1=Branca 2=Preta 3=Parda 4=Amarela 5=Indígena 6=Não informado
EST_CIV = "1"                         # 1=Solteiro 2=Casado 3=Divorciado 4=Separado 5=Viúvo
GRAU_INSTR = "07"                     # 01=Analfabeto...07=Ens.Médio...09=Superior...12=Doutorado

# Endereço
TP_LOGRAD = "R"                       # R=Rua, AV=Avenida, etc.
DSC_LOGRAD = "RUA EXEMPLO"
NR_LOGRAD = "100"
BAIRRO = "CENTRO"
CEP = "01001000"
COD_MUNIC = "3550308"                 # IBGE — 3550308=São Paulo
UF = "SP"

# Vínculo
MATRICULA = "PROC5020221"             # Matrícula que será criada no RET
TP_REG_TRAB = "1"                     # 1=CLT, 2=Estatutário
TP_REG_PREV = "1"                     # 1=RGPS, 2=RPPS, 3=RPPE
CAD_INI = "N"                         # S=Cadastro inicial (dtAdm < obrigatoriedade), N=Admissão normal

# Admissão
DT_ADM = "2024-01-18"                 # Data de admissão (YYYY-MM-DD)
TP_ADMISSAO = "1"                     # 1=Admissão, 2=Transferência, etc.
IND_ADMISSAO = "3"                    # 1=Normal, 2=Decorrente de ação fiscal, 3=Decorrente de decisão judicial
NR_PROC_TRAB = "10029168720245020221" # Número do processo (só se indAdmissao=3)
TP_REG_JOR = "1"                      # 1=Submetido a horário, 2=Atividade externa, 3=Teletrabalho
NAT_ATIVIDADE = "1"                   # 1=Urbano, 2=Rural
DT_BASE = "01"                        # Mês base da categoria profissional
CNPJ_SIND = "00000000000000"          # CNPJ do sindicato

# Cargo / Contrato
NM_CARGO = "AUXILIAR ADMINISTRATIVO"
COD_CBO = "411010"                    # CBO do cargo
COD_CATEG = "101"                     # 101=Empregado geral, 102=Rural, etc.
VR_SAL_FX = "1500.00"                # Salário fixo
UND_SAL_FIXO = "5"                    # 5=Mensal, 1=Hora, 6=Comissão, 7=Variável
TP_CONTR_DUR = "1"                    # 1=Prazo indeterminado, 2=Prazo determinado

# Local de trabalho
DESC_COMP_LOCAL = "ESCRITORIO PRINCIPAL"

# Horário (obrigatório se tpRegJor=1)
QTD_HRS_SEM = "44.00"
TP_JORNADA = "2"                      # 2=Jornada com horário diário
TMP_PARC = "0"                        # 0=Não é tempo parcial
HOR_NOTURNO = "N"
DSC_JORN = "SEG A SEX 08:00 AS 17:00"

# ╔══════════════════════════════════════════════════════════════════╗
# ║                  GERAÇÃO DO XML S-2200                          ║
# ╚══════════════════════════════════════════════════════════════════╝
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtAdmissao/v_S_01_03_00"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')

print("\n" + "=" * 80)
print("ENVIO S-2200 (ADMISSÃO) — PRODUÇÃO RESTRITA")
print(f"Trabalhador: {NOME_TRAB} (CPF: {CPF_TRAB})")
print(f"Matrícula: {MATRICULA} | Admissão: {DT_ADM} | Categoria: {COD_CATEG}")
print("=" * 80)

root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtAdmissao", Id=evento_id)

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

# trabalhador
trab = etree.SubElement(evt, "trabalhador")
etree.SubElement(trab, "cpfTrab").text = CPF_TRAB
etree.SubElement(trab, "nmTrab").text = NOME_TRAB
etree.SubElement(trab, "sexo").text = SEXO
etree.SubElement(trab, "racaCor").text = RACA_COR
etree.SubElement(trab, "estCiv").text = EST_CIV
etree.SubElement(trab, "grauInstr").text = GRAU_INSTR

nascimento = etree.SubElement(trab, "nascimento")
etree.SubElement(nascimento, "dtNascto").text = DT_NASCTO
etree.SubElement(nascimento, "paisNascto").text = "105"
etree.SubElement(nascimento, "paisNac").text = "105"

endereco = etree.SubElement(trab, "endereco")
brasil = etree.SubElement(endereco, "brasil")
etree.SubElement(brasil, "tpLograd").text = TP_LOGRAD
etree.SubElement(brasil, "dscLograd").text = DSC_LOGRAD
etree.SubElement(brasil, "nrLograd").text = NR_LOGRAD
etree.SubElement(brasil, "bairro").text = BAIRRO
etree.SubElement(brasil, "cep").text = CEP
etree.SubElement(brasil, "codMunic").text = COD_MUNIC
etree.SubElement(brasil, "uf").text = UF

# vinculo
vinculo = etree.SubElement(evt, "vinculo")
etree.SubElement(vinculo, "matricula").text = MATRICULA
etree.SubElement(vinculo, "tpRegTrab").text = TP_REG_TRAB
etree.SubElement(vinculo, "tpRegPrev").text = TP_REG_PREV
etree.SubElement(vinculo, "cadIni").text = CAD_INI

info_regime = etree.SubElement(vinculo, "infoRegimeTrab")
info_clt = etree.SubElement(info_regime, "infoCeletista")
etree.SubElement(info_clt, "dtAdm").text = DT_ADM
etree.SubElement(info_clt, "tpAdmissao").text = TP_ADMISSAO
etree.SubElement(info_clt, "indAdmissao").text = IND_ADMISSAO
if IND_ADMISSAO == "3" and NR_PROC_TRAB:
    etree.SubElement(info_clt, "nrProcTrab").text = NR_PROC_TRAB
etree.SubElement(info_clt, "tpRegJor").text = TP_REG_JOR
etree.SubElement(info_clt, "natAtividade").text = NAT_ATIVIDADE
etree.SubElement(info_clt, "dtBase").text = DT_BASE
etree.SubElement(info_clt, "cnpjSindCategProf").text = CNPJ_SIND

info_contrato = etree.SubElement(vinculo, "infoContrato")
etree.SubElement(info_contrato, "nmCargo").text = NM_CARGO
etree.SubElement(info_contrato, "CBOCargo").text = COD_CBO
etree.SubElement(info_contrato, "codCateg").text = COD_CATEG

remuneracao = etree.SubElement(info_contrato, "remuneracao")
etree.SubElement(remuneracao, "vrSalFx").text = VR_SAL_FX
etree.SubElement(remuneracao, "undSalFixo").text = UND_SAL_FIXO

duracao = etree.SubElement(info_contrato, "duracao")
etree.SubElement(duracao, "tpContr").text = TP_CONTR_DUR

local_trab = etree.SubElement(info_contrato, "localTrabalho")
local_geral = etree.SubElement(local_trab, "localTrabGeral")
etree.SubElement(local_geral, "tpInsc").text = "1"
etree.SubElement(local_geral, "nrInsc").text = CNPJ_FULL
etree.SubElement(local_geral, "descComp").text = DESC_COMP_LOCAL

if TP_REG_JOR == "1":
    horario = etree.SubElement(info_contrato, "horContratual")
    etree.SubElement(horario, "qtdHrsSem").text = QTD_HRS_SEM
    etree.SubElement(horario, "tpJornada").text = TP_JORNADA
    etree.SubElement(horario, "tmpParc").text = TMP_PARC
    etree.SubElement(horario, "horNoturno").text = HOR_NOTURNO
    etree.SubElement(horario, "dscJorn").text = DSC_JORN

# Salvar XML
xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
debug_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'debug')
os.makedirs(debug_dir, exist_ok=True)
xml_path = os.path.join(debug_dir, "s2200_admissao.xml")
with open(xml_path, "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-2200 gerado — ID: {evento_id}")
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
    print(f"\n✅ S-2200 ACEITA! Recibo: {recibo}")
    print(f"   Matrícula '{MATRICULA}' criada no RET para {NOME_TRAB}")
else:
    ocorrencias = consulta.get('ocorrencias_estruturadas') or consulta.get('ocorrencias', [])
    print(f"\n❌ S-2200 REJEITADA!")
    for oc in ocorrencias:
        print(f"   Código {oc.get('codigo')}: {oc.get('descricao', oc.get('mensagem', ''))}")
