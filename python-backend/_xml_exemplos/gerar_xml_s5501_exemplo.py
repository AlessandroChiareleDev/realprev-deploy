"""
Gera XML de retorno S-5501 de exemplo para testes
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
import models
from datetime import datetime

CPF_TRAB = "80804799253"
PROCESSO = "0000389-04.2025.5.08.0117"

db = SessionLocal()

# Buscar dados do trabalhador
trabalhador = db.query(models.IdeTrab).filter(
    models.IdeTrab.cpfTrab == CPF_TRAB
).first()

if not trabalhador:
    print("Trabalhador não encontrado!")
    exit(1)

# Buscar último envio bem-sucedido
ultimo_envio = db.query(models.ReposWebService).filter(
    models.ReposWebService.cpfTrab == CPF_TRAB,
    models.ReposWebService.processo == PROCESSO,
    models.ReposWebService.status == 'S'
).order_by(models.ReposWebService.dtenvio.desc()).first()

nr_recibo = ultimo_envio.nrorecibo if ultimo_envio else "1.1.202601.0000000012526702250"

# Buscar empregador
empregador = db.query(models.IdeEmpregador).first()
cnpj = empregador.nrinsc if empregador else "95591723"

# Buscar períodos de cálculo
periodos = db.query(models.CalcTrib).filter(
    models.CalcTrib.ide_trab_id == trabalhador.id
).order_by(models.CalcTrib.perRef).all()

print(f"Encontrados {len(periodos)} períodos")

# Gerar XML S-5501
xml_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtTribProcTrab/v_S_01_03_00">
  <evtTribProcTrab Id="ID{cnpj}{datetime.now().strftime('%Y%m%d%H%M%S')}">
    <ideEvento>
      <nrRecArqBase>{nr_recibo}</nrRecArqBase>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>{cnpj}</nrInsc>
    </ideEmpregador>
    <ideProc>
      <nrProcTrab>{PROCESSO}</nrProcTrab>
      <perApur>2025-12</perApur>
'''

# Adicionar infoTributos para cada período
for periodo in periodos:
    xml_content += f'''      <infoTributos>
        <perRef>{periodo.perRef}</perRef>
'''
    
    # Buscar contribuições do período
    crs = db.query(models.InfoCRContrib).filter(
        models.InfoCRContrib.calc_trib_id == periodo.id
    ).all()
    
    for cr in crs:
        xml_content += f'''        <infoCRContrib>
          <tpCR>{str(cr.tpCR).zfill(6)}</tpCR>
          <vrCR>{float(cr.vrCR):.2f}</vrCR>
        </infoCRContrib>
'''
    
    xml_content += '''      </infoTributos>
'''

# Adicionar IRRF
irrf_list = db.query(models.InfoCRIRRF).filter(
    models.InfoCRIRRF.ide_trab_id == trabalhador.id
).all()

if irrf_list:
    # IRRF vai no último infoTributos ou em separado
    # Segundo o XSD, infoCRIRRF fica dentro de ideProc, não dentro de infoTributos
    for irrf in irrf_list:
        xml_content += f'''      <infoCRIRRF>
        <tpCR>{str(irrf.tpCR).zfill(6)}</tpCR>
        <vrCR>{float(irrf.vrCR):.2f}</vrCR>
      </infoCRIRRF>
'''

xml_content += '''    </ideProc>
  </evtTribProcTrab>
</eSocial>
'''

# Salvar arquivo
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
filename = f"S2501_{CPF_TRAB}_{PROCESSO.replace('/', '-')}_RETORNO_S5501_{timestamp}.xml"
filepath = os.path.join("Repositorio_XML", filename)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(xml_content)

print(f"✅ XML S-5501 gerado: {filename}")
print(f"   Períodos: {len(periodos)}")
print(f"   IRRF: {len(irrf_list)}")
print(f"   Recibo base: {nr_recibo}")

db.close()
