"""
Envio S-2200 (Admissão) - Produção Restrita
Registra o trabalhador SILVIO LUIS ALVES DOS SANTOS na APPA SERVICOS
para que o S-2500 consiga referenciar a matrícula.

Dados extraídos do draft S-2500 ID=7.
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

# === DADOS ===
CNPJ_BASE = "05969071"
CNPJ_FULL = "05969071000110"
CNPJ_ID = CNPJ_BASE.ljust(14, '0')  # 05969071000000 para event ID
CPF_TRANSMISSOR = "09332337870"
NAMESPACE = "http://www.esocial.gov.br/schema/evt/evtAdmissao/v_S_01_03_00"

# Dados do trabalhador SILVIO (do draft S-2500 ID=7)
CPF_TRAB = "12754380833"
NOME_TRAB = "SILVIO LUIS ALVES DOS SANTOS"
DT_NASCTO = "1969-02-14"
MATRICULA = "SILVIO20180205"  # Matrícula para cadastro (será referenciada no S-2500)
COD_CATEG = "101"   # Empregado geral
COD_CBO = "782510"  # CBO do draft
DT_ADM = "2018-02-05"  # dtAdmOrig do draft (dentro do período S-1000 iniValid=2018-01)

print("\n" + "="*80)
print("ENVIO S-2200 (ADMISSÃO) - PRODUÇÃO RESTRITA")
print(f"Trabalhador: {NOME_TRAB} (CPF: {CPF_TRAB})")
print(f"Empregador: APPA SERVICOS (CNPJ: {CNPJ_BASE})")
print(f"Matrícula: {MATRICULA}")
print(f"Data Admissão: {DT_ADM}")
print(f"CBO: {COD_CBO}")
print("="*80)

# === 1. GERAR XML S-2200 ===
root = etree.Element("eSocial", nsmap={None: NAMESPACE})
timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
seq = str(random.randint(10000, 99999))
evento_id = f"ID1{CNPJ_ID}{timestamp}{seq}"

evt = etree.SubElement(root, "evtAdmissao", Id=evento_id)

# ideEvento
ide_evento = etree.SubElement(evt, "ideEvento")
etree.SubElement(ide_evento, "indRetif").text = "1"  # Original
etree.SubElement(ide_evento, "tpAmb").text = "2"     # Produção Restrita
etree.SubElement(ide_evento, "procEmi").text = "1"    # Aplicativo do empregador
etree.SubElement(ide_evento, "verProc").text = "1.0"

# ideEmpregador
ide_emp = etree.SubElement(evt, "ideEmpregador")
etree.SubElement(ide_emp, "tpInsc").text = "1"       # CNPJ
etree.SubElement(ide_emp, "nrInsc").text = CNPJ_BASE # 8 dígitos (raiz)

# trabalhador
trabalhador = etree.SubElement(evt, "trabalhador")
etree.SubElement(trabalhador, "cpfTrab").text = CPF_TRAB
etree.SubElement(trabalhador, "nmTrab").text = NOME_TRAB
etree.SubElement(trabalhador, "sexo").text = "M"       # Masculino
etree.SubElement(trabalhador, "racaCor").text = "2"    # Parda
etree.SubElement(trabalhador, "estCiv").text = "1"     # Solteiro
etree.SubElement(trabalhador, "grauInstr").text = "07" # Ensino médio completo

# nascimento
nascimento = etree.SubElement(trabalhador, "nascimento")
etree.SubElement(nascimento, "dtNascto").text = DT_NASCTO
etree.SubElement(nascimento, "paisNascto").text = "105"  # Brasil
etree.SubElement(nascimento, "paisNac").text = "105"

# endereco
endereco = etree.SubElement(trabalhador, "endereco")
brasil = etree.SubElement(endereco, "brasil")
etree.SubElement(brasil, "tpLograd").text = "R"
etree.SubElement(brasil, "dscLograd").text = "RUA EXEMPLO"
etree.SubElement(brasil, "nrLograd").text = "100"
etree.SubElement(brasil, "bairro").text = "CENTRO"
etree.SubElement(brasil, "cep").text = "80060170"     # CEP Curitiba (APPA é de Curitiba)
etree.SubElement(brasil, "codMunic").text = "4106902"  # Curitiba
etree.SubElement(brasil, "uf").text = "PR"

# vinculo
vinculo = etree.SubElement(evt, "vinculo")
etree.SubElement(vinculo, "matricula").text = MATRICULA
etree.SubElement(vinculo, "tpRegTrab").text = "1"  # CLT
etree.SubElement(vinculo, "tpRegPrev").text = "1"  # RGPS
etree.SubElement(vinculo, "cadIni").text = "S"     # Cadastro inicial (trabalhador já existente)

# infoRegimeTrab
info_regime = etree.SubElement(vinculo, "infoRegimeTrab")
info_clt = etree.SubElement(info_regime, "infoCeletista")
etree.SubElement(info_clt, "dtAdm").text = DT_ADM
etree.SubElement(info_clt, "tpAdmissao").text = "1"     # Admissão
etree.SubElement(info_clt, "indAdmissao").text = "1"     # Normal
etree.SubElement(info_clt, "tpRegJor").text = "1"        # Submetido a horário
etree.SubElement(info_clt, "natAtividade").text = "1"    # Trabalho urbano
etree.SubElement(info_clt, "dtBase").text = "01"         # Mês base da categoria
etree.SubElement(info_clt, "cnpjSindCategProf").text = "00000000000000"

# infoContrato
info_contrato = etree.SubElement(vinculo, "infoContrato")
etree.SubElement(info_contrato, "nmCargo").text = "MOTORISTA"
etree.SubElement(info_contrato, "CBOCargo").text = COD_CBO  # 782510
etree.SubElement(info_contrato, "codCateg").text = COD_CATEG  # 101

# remuneracao
remuneracao = etree.SubElement(info_contrato, "remuneracao")
etree.SubElement(remuneracao, "vrSalFx").text = "2052.05"  # Salário da primeira remuneração
etree.SubElement(remuneracao, "undSalFixo").text = "5"      # Mensal

# duracao
duracao = etree.SubElement(info_contrato, "duracao")
etree.SubElement(duracao, "tpContr").text = "1"  # Prazo indeterminado

# localTrabalho
local_trab = etree.SubElement(info_contrato, "localTrabalho")
local_trab_geral = etree.SubElement(local_trab, "localTrabGeral")
etree.SubElement(local_trab_geral, "tpInsc").text = "1"
etree.SubElement(local_trab_geral, "nrInsc").text = CNPJ_FULL
etree.SubElement(local_trab_geral, "descComp").text = "SEDE PRINCIPAL"

# horContratual - obrigatório se tpRegJor = 1
horario = etree.SubElement(info_contrato, "horContratual")
etree.SubElement(horario, "qtdHrsSem").text = "44.00"
etree.SubElement(horario, "tpJornada").text = "2"     # Jornada com horário diário
etree.SubElement(horario, "tmpParc").text = "0"        # Não é tempo parcial
etree.SubElement(horario, "horNoturno").text = "N"
etree.SubElement(horario, "dscJorn").text = "SEG A SEX 08:00 AS 17:00"

xml_string = etree.tostring(root, pretty_print=True, encoding='unicode')
os.makedirs("debug", exist_ok=True)
with open("debug/s2200_silvio.xml", "w", encoding="utf-8") as f:
    f.write(xml_string)
print(f"\n[1] XML S-2200 gerado - ID: {evento_id}")
print(f"    Salvo em: debug/s2200_silvio.xml")

# === 2. ASSINAR ===
print("\n[2] Assinando XML...")
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute('SELECT arquivo_path, senha_encrypted FROM certificados WHERE ativo=1 LIMIT 1')
row = c.fetchone()
conn.close()

if not row:
    print("*** ERRO: Nenhum certificado ativo encontrado! ***")
    sys.exit(1)

cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), row[0])
senha = CertificateManager.decrypt_password(row[1])

signed_path = XMLSignatureManager.sign_xml("debug/s2200_silvio.xml", cert_path, senha)
print(f"    XML assinado: {signed_path}")

# === 3. ENVIAR ===
print("\n[3] Enviando para eSocial (Produção Restrita)...")
client = ESocialClient()
resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='2',  # Grupo 2 = Eventos Não Periódicos (S-2200)
    tp_insc_empregador='1',
    nr_insc_empregador=CNPJ_BASE,
    tp_insc_transmissor='2',
    nr_insc_transmissor=CPF_TRANSMISSOR
)

print(f"\n    RESULTADO ENVIO:")
print(json.dumps(resultado, indent=2, ensure_ascii=False))

protocolo = resultado.get('protocolo')
if not protocolo:
    print("\n*** SEM PROTOCOLO - Envio falhou ***")
    sys.exit(1)

print(f"\n    Protocolo: {protocolo}")

# === 4. CONSULTAR ===
print(f"\n[4] Aguardando 15s para processar...")
time.sleep(15)

print("    Consultando resultado...")
resultado_consulta = client.consultar_lote(
    protocolo=protocolo,
    cert_path=cert_path,
    cert_password=senha
)

print(f"\n    RESULTADO CONSULTA:")
print(json.dumps(resultado_consulta, indent=2, ensure_ascii=False))

# Verificar se foi aceito
if resultado_consulta.get('sucesso'):
    recibo = resultado_consulta.get('recibo')
    print(f"\n{'='*80}")
    print(f"✅ S-2200 ACEITA! Recibo: {recibo}")
    print(f"   Trabalhador: {NOME_TRAB}")
    print(f"   CPF: {CPF_TRAB}")
    print(f"   Matrícula: {MATRICULA}")
    print(f"   Data Admissão: {DT_ADM}")
    print(f"{'='*80}")
else:
    ocorrencias = resultado_consulta.get('ocorrencias_estruturadas') or resultado_consulta.get('ocorrencias', [])
    print(f"\n{'='*80}")
    print(f"❌ S-2200 REJEITADA!")
    for oc in ocorrencias:
        if isinstance(oc, dict):
            print(f"   [{oc.get('codigo')}] {oc.get('descricao')}")
        else:
            print(f"   {oc}")
    print(f"{'='*80}")
