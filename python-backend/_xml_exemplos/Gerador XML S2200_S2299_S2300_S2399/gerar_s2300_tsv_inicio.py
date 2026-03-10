"""
Gerador e Enviador S-2300 (Início de TSVE — Trabalhador Sem Vínculo de Emprego)
================================================================================
Registra trabalhador TSVE (avulso, diretor, estagiário, etc.) no RET do eSocial.
Pré-requisito para S-2500 com tpContr=6.

Categorias TSVE comuns (tabela 01 eSocial):
  201 = Trabalhador Avulso Portuário
  202 = Trabalhador Avulso Não Portuário
  721 = Contribuinte Individual — Diretor não empregado com FGTS
  722 = Contribuinte Individual — Diretor não empregado sem FGTS
  723 = Contribuinte Individual — Empresário, sócio e membro de conselho
  901 = Estagiário
  etc.

Uso: Editar a seção DADOS DO TSVE abaixo e rodar:
  cd python-backend
  py _xml_exemplos/Gerador XML S2200_S2299_S2300_S2399/gerar_s2300_tsv_inicio.py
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
# ║                     DADOS DO TSVE                               ║
# ║  >>> EDITAR AQUI PARA CADA NOVO ENVIO <<<                      ║
# ╚══════════════════════════════════════════════════════════════════╝
CPF_TRAB = "11634750845"              # CPF do trabalhador
NOME_TRAB = "DOMINGOS RIBEIRO DE SOUSA"
DT_NASCTO = "1960-01-15"
SEXO = "M"
RACA_COR = "2"
EST_CIV = "1"
GRAU_INSTR = "07"

# Endereço
TP_LOGRAD = "R"
DSC_LOGRAD = "RUA DAS PALMEIRAS"
NR_LOGRAD = "250"
BAIRRO = "CENTRO"
CEP = "80060170"
COD_MUNIC = "4106902"                 # Curitiba-PR
UF = "PR"

# Dados do vínculo TSVE
MATRICULA = "TSVE5020323"             # Matrícula que será criada no RET
COD_CATEG = "202"                     # 202=Avulso Não Portuário (ver lista acima)
DT_INICIO = "2017-10-01"             # Data início TSVE (YYYY-MM-DD)
NAT_ATIVIDADE = "1"                   # 1=Urbano, 2=Rural

# cadIni: S se dtInicio < data obrigatoriedade eSocial do empregador (geralmente 01/2018-03/2018)
#         N se dtInicio >= obrigatoriedade
CAD_INI = "S"

# CBO do TSVE (obrigatório para categorias 7xx — Contribuinte Individual)
# Para avulsos (2xx), pode não ser obrigatório dependendo do XSD
COD_CBO = "782510"                    # CBO da função

# Dados complementares para categorias específicas:
# Para 721/722 (Diretor não empregado):
CNPJ_SIND = ""                        # CNPJ do sindicato (se aplicável)
# Para 901 (Estagiário):
NAT_ESTAGIO = ""                      # 1=Obrigatório, 2=Não obrigatório
NR_APOL_SEG = ""                      # Número apólice seguro

# ╔══════════════════════════════════════════════════════════════════╗
# ║                  GERAÇÃO DO XML S-2300                          ║
# ╚══════════════════════════════════════════════════════════════════╝
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtTSVInicio/v_S_01_03_00"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')

print("\n" + "=" * 80)
print("ENVIO S-2300 (INÍCIO TSVE) — PRODUÇÃO RESTRITA")
print(f"Trabalhador: {NOME_TRAB} (CPF: {CPF_TRAB})")
print(f"Matrícula: {MATRICULA} | Categoria: {COD_CATEG} | Início: {DT_INICIO}")
print(f"cadIni: {CAD_INI}")
print("=" * 80)

root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtTSVInicio", Id=evento_id)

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

# infoTSVInicio
info_tsv = etree.SubElement(evt, "infoTSVInicio")
etree.SubElement(info_tsv, "cadIni").text = CAD_INI
etree.SubElement(info_tsv, "matricula").text = MATRICULA
etree.SubElement(info_tsv, "codCateg").text = COD_CATEG
etree.SubElement(info_tsv, "dtInicio").text = DT_INICIO
etree.SubElement(info_tsv, "natAtividade").text = NAT_ATIVIDADE

# infoComplementares (condicional por categoria)
categ_num = int(COD_CATEG) if COD_CATEG else 0

if categ_num in [721, 722]:
    # Diretor não empregado
    info_compl = etree.SubElement(info_tsv, "infoComplementares")
    info_dir = etree.SubElement(info_compl, "infoDirigenteSindical") if categ_num >= 900 else None
    # Para diretores, pode adicionar dados do FGTS
    if COD_CBO:
        cargo_fun = etree.SubElement(info_compl, "cargoFuncao")
        etree.SubElement(cargo_fun, "nmCargo").text = "DIRETOR"
        etree.SubElement(cargo_fun, "CBOCargo").text = COD_CBO

# Salvar XML
xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
debug_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'debug')
os.makedirs(debug_dir, exist_ok=True)
xml_path = os.path.join(debug_dir, "s2300_tsv_inicio.xml")
with open(xml_path, "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-2300 gerado — ID: {evento_id}")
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
    print(f"\n✅ S-2300 ACEITO! Recibo: {recibo}")
    print(f"   Matrícula TSVE '{MATRICULA}' criada no RET para {NOME_TRAB}")
    print(f"   Categoria: {COD_CATEG} | Início: {DT_INICIO}")
else:
    ocorrencias = consulta.get('ocorrencias_estruturadas') or consulta.get('ocorrencias', [])
    print(f"\n❌ S-2300 REJEITADO!")
    for oc in ocorrencias:
        print(f"   Código {oc.get('codigo')}: {oc.get('descricao', oc.get('mensagem', ''))}")
