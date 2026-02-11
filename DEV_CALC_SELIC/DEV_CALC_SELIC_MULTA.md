#Verificar se o código corresponderá corretamente exemplo: um resultado de 13,64, período 10/2017, vencimento 02/2026 tem que gerar 9,50 de juros selic totalizando 23,14 (na simulação pode desconsiderar o resultado de multa ela será calulada, mas não será gerada no relatório até nova orientação legal, mas deve ser calculada e qual ajuste será futuramente) 
#nome do arquivo: atualizacao_inss.py

from sqlalchemy import Column, String, Date, DECIMAL, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class ResultCalc(Base):
    __tablename__ = 'ResultCalc'

    cpf = Column(String, ForeignKey('ide_trabs.cpfTrab'), primary_key=True)
    proceso = Column(String, primary_key=True)
    periodo = Column(Date, primary_key=True)
    codfpas = Column(String(3))
    cod_terc = Column(String(4))
    basecal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    basecaldec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insscal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    inssdec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insstotal = Column(DECIMAL(10, 2), default=Decimal("0.00"))

class EvtContProcs(Base):
    __tablename__ = 'evt_cont_procs'

    proceso = Column(String, primary_key=True)
    PerApurPgto = Column(Date)  # Data de pagamento
#---------------------------
def atualizar_todos_resultados(session: Session):
    """
    Atualiza todos os registros de ResultCalc com base na data de pagamento
    da tabela evt_cont_procs.
    """
    registros = session.query(ResultCalc).all()
    resultados_export = []

    for reg in registros:
        # Buscar data de pagamento vinculada ao mesmo processo
        pagamento = session.query(EvtContProcs).filter(
            EvtContProcs.proceso == reg.proceso
        ).first()

        if pagamento and pagamento.PerApurPgto:
            resultado = calcular_dctfweb(reg.basecal, reg.periodo, pagamento.PerApurPgto)

            # Atualizar campos no banco
            reg.basecal = resultado["principal"]
            reg.insscal = resultado["juros"]
            reg.inssdec = resultado["multa"]
            reg.insstotal = resultado["total"]

            # Guardar para relatório
            resultados_export.append({
                "cpf": reg.cpf,
                "proceso": reg.proceso,
                "periodo": reg.periodo.strftime("%d/%m/%Y"),
                "data_pagamento": pagamento.PerApurPgto.strftime("%d/%m/%Y"),
                "principal": float(resultado["principal"]),
                "juros": float(resultado["juros"]),
                "multa": float(resultado["multa"]),
                "total": float(resultado["total"]),
                "percentual_selic": resultado["percentual_selic"],
                "dias_atraso": resultado["dias_atraso"],
                "multa_percentual": resultado["multa_percentual"]
            })

    session.commit()

    # Exportar relatório em CSV
    df_export = pd.DataFrame(resultados_export)
    df_export.to_csv("relatorio_dctfweb.csv", index=False)
    print("Registros atualizados e relatório exportado com sucesso!")
	
#Planjejamento DEV
	
#Tabelas envolvidas quando for lançamento manual:

1) Criar tabela para armazenar correções de juros selic e multa - nome da tabela: lanc_manu_correc
1.1)A tabela precisa ter o relationship com entre as tabelas do grupo de lançamento manual, pois nela somente será armazenado os dados das correções
1.1.2) Columns id, perRef, perApurPgto, vrCR, percentual_selic, dias_atraso, multa_percentual, vrCR_at
2) Quando o usuário salvar os lançamentos manuais executa o código atualizacao_inss.py
3) Quando o usuário excluir o processo deve limpar esta tabela também

class EvtContProc(database.Base):
    __tablename__ = "evt_cont_procs"
    id = Column(Integer, primary_key=True, index=True)
    tpProc = Column(Integer)
    nrProcTrab = Column(String)
    perApurPgto = Column(String)											#Referência para o cálculo 
    ideSeqProc = Column(String)
    obs = Column(String, nullable=True)
    perprocini = Column(String, nullable=True)
    perprocfim = Column(String, nullable=True)

    ide_empregador_id = Column(Integer, ForeignKey("ide_empregadors.id"))
    ide_proc_id = Column(Integer, ForeignKey("ide_procs.id"))
    ide_evento_id = Column(Integer, ForeignKey("ide_eventos.id"))

    ideEmpregador = relationship("IdeEmpregador", back_populates="evtContProcs")
    ideProc = relationship("IdeProc", back_populates="evtContProcs")
    ideEvento = relationship("IdeEvento", back_populates="evtContProcs")
    ideTrabs = relationship("IdeTrab", back_populates="evtContProc")	

class InfoCRContrib(database.Base):
    __tablename__ = "info_cr_contribs"
    id = Column(Integer, primary_key=True, index=True)
    tpCR = Column(Integer)
    vrCR = Column(DECIMAL(14, 2)) 											#Base de atualização do juros selic e multa
    descrRec = Column(String, nullable=True) #Added from frontend

    calc_trib_id = Column(Integer, ForeignKey("calc_tribs.id"))
    calcTrib = relationship("CalcTrib", back_populates="infoCRContrib")	
	
class CalcTrib(database.Base):
    __tablename__ = "calc_tribs"
    id = Column(Integer, primary_key=True, index=True)
    perRef = Column(String) 												#Referência para o cálculo
    vrBcCpMensal = Column(DECIMAL(14, 2))
    vrBcCp13 = Column(DECIMAL(14, 2))
    vrinss = Column(DECIMAL(14,2))
    vrinss13  = Column(DECIMAL(14,2))

    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id"))
    ideTrab = relationship("IdeTrab", back_populates="calcTribs")
    infoCRContrib = relationship("InfoCRContrib", back_populates="calcTrib", cascade="all, delete-orphan")	
	
#Tabelas envolvidas quando o cálculo for automático 100%:
1) Criar tabela para armazenar correções de juros selic e multa - nome da tabela: calcAuto100_correc
1.1)A tabela precisa ter o relationship com entre as tabelas do grupo automático 100%, pois nela somente será armazenado os dados das correções
1.1.2) Columns id, periodo, perApurPgto , insstotal , perc_selic_inssT, dias_atraso_inssT, multa_perc_inssT , gilrat , perc_selic_gilrat, dias_atraso_gilrat, multa_perc_gilrat , 
contribpatronal , perc_selic_patron, dias_atraso_patron, multa_perc_patron , saleduc , perc_selic_seduc, dias_atraso_seduc, multa_perc_seduc ,  incra , perc_selic_inc, dias_atraso_inc, multa_perc_inc ,  
senai , perc_selic_senai, dias_atraso_senai, multa_perc_senai ,  sesi , perc_selic_sesi, dias_atraso_sesi, multa_perc_sesi ,  sebrae , perc_selic_sebrae, dias_atraso_sebrae, multa_perc_sebrae ,  
senac , perc_selic_senac, dias_atraso_senac, multa_perc_senac , sesc , perc_selic_sesc, dias_atraso_sesc, multa_perc_sesc , dpc , perc_selic_dpc, dias_atraso_dpc, multa_perc_dpc , 
fundaerov , perc_selic_aerov, dias_atraso_aerov, multa_perc_aerov , sest , perc_selic_sest, dias_atraso_sest, multa_perc_sest , senat , perc_selic_senat, dias_atraso_senat, multa_perc_senat , 
senar , perc_selic_senar, dias_atraso_senar, multa_perc_senar , sescoop , perc_selic_sescoop, dias_atraso_sescoop, multa_perc_sescoop 
2) Quando o usuário salvar os lançamentos manuais executa o código atualizacao_inss.py
3) Quando o usuário excluir o processo deve limpar esta tabela também

class EvtContProc(database.Base):
    __tablename__ = "evt_cont_procs"
    id = Column(Integer, primary_key=True, index=True)
    tpProc = Column(Integer)
    nrProcTrab = Column(String)
    perApurPgto = Column(String)											#Referência para o cálculo 
    ideSeqProc = Column(String)
    obs = Column(String, nullable=True)
    perprocini = Column(String, nullable=True)
    perprocfim = Column(String, nullable=True)

    ide_empregador_id = Column(Integer, ForeignKey("ide_empregadors.id"))
    ide_proc_id = Column(Integer, ForeignKey("ide_procs.id"))
    ide_evento_id = Column(Integer, ForeignKey("ide_eventos.id"))

    ideEmpregador = relationship("IdeEmpregador", back_populates="evtContProcs")
    ideProc = relationship("IdeProc", back_populates="evtContProcs")
    ideEvento = relationship("IdeEvento", back_populates="evtContProcs")
    ideTrabs = relationship("IdeTrab", back_populates="evtContProc")


class ResultCalc(database.Base):
    __tablename__ = 'ResultCalc'

    cpf = Column(String, ForeignKey('ide_trabs.cpfTrab'), primary_key=True)
    proceso = Column(String, primary_key=True)
    periodo = Column(Date, primary_key=True)								#Referência para o cálculo
    codfpas = Column(String(3))  # Código FPAS usado no cálculo
    cod_terc = Column(String(4))  # Código de Terceiros usado no cálculo
    basecal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    basecaldec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insscal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    inssdec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insstotal = Column(DECIMAL(10,2), default=Decimal("0.00")) 				#Base de atualização do juros selic e multa
    codreceitainss = Column(String(6))
    gilrat = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    codreceitagilrat = Column(String(6))
    contribpatronal = Column(DECIMAL(10, 2), default=Decimal("0.00"))		#Base de atualização do juros selic e multa
    contribpatrondecreceita = Column(String(6))
    saleduc = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    saleducreceita = Column(String(6))
    incra = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    incrareceita = Column(String(6))
    senai = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senaireceita = Column(String(6))
    sesi = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sesireceita = Column(String(6))
    sebrae = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    sebraireceita = Column(String(6))
    senac = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senacreceita = Column(String(6))
    sesc = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sescreceita = Column(String(6))
    dpc = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    dpcreceita = Column(String(6))
    fundaerov = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    fundaerocreceita = Column(String(6))
    sest = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sestreceita = Column(String(6))
    senat = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senatreceita = Column(String(6))
    senar = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senarreceita = Column(String(6))
    sescoop = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    sescoopreceita = Column(String(6))

    ideTrab = relationship("IdeTrab", back_populates="result_calcs", foreign_keys=[cpf])


#Tabelas envolvidas quando o cálculo for automático parcelamento:
1) Criar tabela para armazenar correções de juros selic e multa - nome da tabela: calcAutoParc_correc
1.1)A tabela precisa ter o relationship com entre as tabelas do grupo automático 100%, pois nela somente será armazenado os dados das correções
1.1.2) Columns id , periodo , mesano_pagto , insstotal , perc_selic_inssT, dias_atraso_inssT, multa_perc_inssT , gilrat , perc_selic_gilrat, dias_atraso_gilrat, multa_perc_gilrat , 
contribpatronal , perc_selic_patron, dias_atraso_patron, multa_perc_patron , saleduc , perc_selic_seduc, dias_atraso_seduc, multa_perc_seduc ,  incra , perc_selic_inc, dias_atraso_inc, multa_perc_inc ,  
senai , perc_selic_senai, dias_atraso_senai, multa_perc_senai ,  sesi , perc_selic_sesi, dias_atraso_sesi, multa_perc_sesi ,  sebrae , perc_selic_sebrae, dias_atraso_sebrae, multa_perc_sebrae ,  
senac , perc_selic_senac, dias_atraso_senac, multa_perc_senac , sesc , perc_selic_sesc, dias_atraso_sesc, multa_perc_sesc , dpc , perc_selic_dpc, dias_atraso_dpc, multa_perc_dpc , 
fundaerov , perc_selic_aerov, dias_atraso_aerov, multa_perc_aerov , sest , perc_selic_sest, dias_atraso_sest, multa_perc_sest , senat , perc_selic_senat, dias_atraso_senat, multa_perc_senat , 
senar , perc_selic_senar, dias_atraso_senar, multa_perc_senar , sescoop , perc_selic_sescoop, dias_atraso_sescoop, multa_perc_sescoop 
2) Quando o usuário salvar os lançamentos manuais executa o código atualizacao_inss.py
3) Quando o usuário excluir o processo deve limpar esta tabela também

class parcelamento(database.Base):
    __tablename__ = 'parcelamento'
    parcela = Column(Integer, nullable=False, primary_key=True)
    mesano_pagto = Column(Date, primary_key=True)							#Referência para o cálculo
    cpf = Column(String, ForeignKey('ide_trabs.cpfTrab'), primary_key=True)
    proceso = Column(String, primary_key=True)
    periodo = Column(Date, primary_key=True)								#Referência para o cálculo
    basecal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    basecaldec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insscal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    inssdec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insstotal = Column(DECIMAL(10,2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    codreceitainss = Column(String(6))
    gilrat = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    codreceitagilrat = Column(String(6))
    contribpatronal = Column(DECIMAL(10, 2), default=Decimal("0.00"))		#Base de atualização do juros selic e multa
    contribpatrondecreceita = Column(String(6))
    saleduc = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    saleducreceita = Column(String(6))
    incra = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    incrareceita = Column(String(6))
    senai = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senaireceita = Column(String(6))
    sesi = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sesireceita = Column(String(6))
    sebrae = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    sebraireceita = Column(String(6))
    senac = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senacreceita = Column(String(6))
    sesc = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sescreceita = Column(String(6))
    dpc = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    dpcreceita = Column(String(6))
    fundaerov = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    fundaerocreceita = Column(String(6))
    sest = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    sestreceita = Column(String(6))
    senat = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senatreceita = Column(String(6))
    senar = Column(DECIMAL(10, 2), default=Decimal("0.00"))					#Base de atualização do juros selic e multa
    senarreceita = Column(String(6))
    sescoop = Column(DECIMAL(10, 2), default=Decimal("0.00"))				#Base de atualização do juros selic e multa
    sescoopreceita = Column(String(6))

    ideTrab = relationship("IdeTrab", back_populates="parcelamentos", foreign_keys=[cpf])

    __table_args__ = (
        PrimaryKeyConstraint('parcela', 'mesano_pagto', 'cpf', 'proceso', 'periodo', name='pk_parcela_mesano_pagto_cpf_proc_per'),
        Index('idx_parcela_mesano_pagto_cpf_proc_per', 'cpf'),
    )