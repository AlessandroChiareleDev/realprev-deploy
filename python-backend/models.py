from decimal import Decimal
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    ForeignKey,
    DateTime,
    DECIMAL,
    func,
    Date,
    Text,
    PrimaryKeyConstraint, # Adicionado
    UniqueConstraint, # Adicionado
    Index, # Adicionado
    ForeignKeyConstraint, # Adicionado
    Enum
)
from datetime import datetime
from sqlalchemy.orm import relationship, foreign
import database
from datetime import datetime, timezone, timedelta
import pytz

# This file will contain all the SQLAlchemy models, correctly structured
# to match the form data and the database schema we reverse-engineered
# from the Node.js backend's migrations.

class IdeEmpregador(database.Base):
    __tablename__ = "ide_empregadors"
    id = Column(Integer, primary_key=True, index=True)
    tplnsc = Column(Integer)
    nrinsc = Column(String, unique=True) # Assuming nrInsc is unique
    # These were in the frontend state but not in the node model, adding them here.
    codCNAE = Column(String, nullable=True)
    natJur = Column(String, nullable=True)
    nome = Column(String, nullable=True)  # Nome para exibir no frontend (prioridade: nome_fantasia > razao_social)
    razao_social = Column(String, nullable=True)
    nome_fantasia = Column(String, nullable=True)
    fae_id = Column(String(2), ForeignKey('fae.id'), nullable=True) # Added fae_id
    coop = Column(String(1), default='N')  # Cooperativa
    ccp = Column(String(1), default='N')   # Rural (Folha de Pagamento)
    agro = Column(String(1), default='N')  # Agroindústria Dec. 1.146
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)  # Usuário dono da empresa
    
    # DADOS SIMPLES NACIONAL (cache do SERPRO)
    optante_simples = Column(Boolean, nullable=True)  # É optante do Simples Nacional?
    optante_mei = Column(Boolean, nullable=True)      # É MEI?
    data_opcao_simples = Column(String, nullable=True)  # Data de opção pelo Simples
    data_opcao_mei = Column(String, nullable=True)      # Data de enquadramento MEI
    simples_consultado_em = Column(DateTime, nullable=True)  # Quando foi consultado
    evtContProcs = relationship("EvtContProc", back_populates="ideEmpregador")
    fae = relationship("Fae", back_populates="ideEmpregadors", foreign_keys=[fae_id])
    user = relationship("User", backref="empresas", foreign_keys=[user_id])


class IdeProc(database.Base):
    __tablename__ = "ide_procs"
    id = Column(Integer, primary_key=True, index=True)
    nrProc = Column(String)
    tpProc = Column(Integer)
    evtContProcs = relationship("EvtContProc", back_populates="ideProc")

class IdeEvento(database.Base):
    __tablename__ = "ide_eventos"
    id = Column(Integer, primary_key=True, index=True)
    # Assuming fields based on typical eSocial structure
    indRetif = Column(Integer, nullable=True)
    nrRecibo = Column(String, nullable=True)
    tpAmb = Column(Integer, default=1)
    procEmi = Column(Integer, default=1)
    verProc = Column(String, default="1.0")
    evtContProcs = relationship("EvtContProc", back_populates="ideEvento")


class EvtContProc(database.Base):
    __tablename__ = "evt_cont_procs"
    id = Column(Integer, primary_key=True, index=True)
    tpProc = Column(Integer)
    nrProcTrab = Column(String)
    perApurPgto = Column(String)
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


class IdeTrab(database.Base):
    __tablename__ = "ide_trabs"
    id = Column(Integer, primary_key=True, index=True)
    cpfTrab = Column(String, index=True)  # Removido unique para permitir mesmo CPF em empresas diferentes
    observacao = Column(String, nullable=True)
    has_installment = Column(Boolean, default=False)
    installment_type = Column(String, nullable=True)
    num_installments = Column(Integer, nullable=True)
    manual_entry_mode = Column(String, nullable=True)  # 'sim', 'nao', or null
    data_nascimento = Column(String, nullable=True)  # Data de nascimento
    
    # DADOS CAEPF (cache do SERPRO)
    tem_caepf = Column(Boolean, nullable=True)  # Tem inscrição CAEPF?
    caepf_numero = Column(String, nullable=True)  # Número da inscrição CAEPF
    caepf_tipo = Column(String, nullable=True)    # Tipo (produtor rural, empregador doméstico, etc)
    caepf_consultado_em = Column(DateTime, nullable=True)  # Quando foi consultado
    
    # EMPRESA DO FUNCIONÁRIO
    company_id = Column(Integer, ForeignKey("ide_empregadors.id"), nullable=True)
    company = relationship("IdeEmpregador", backref="employees")
    
    # USUÁRIO DONO DO FUNCIONÁRIO
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)

    evt_cont_proc_id = Column(Integer, ForeignKey("evt_cont_procs.id"))
    evtContProc = relationship("EvtContProc", back_populates="ideTrabs")

    calcTribs = relationship("CalcTrib", back_populates="ideTrab", cascade="all, delete-orphan")
    infoCRIRRFs = relationship("InfoCRIRRF", back_populates="ideTrab", cascade="all, delete-orphan")
    infoIRComplem = relationship("InfoIRComplem", uselist=False, back_populates="ideTrab", cascade="all, delete-orphan")
    parcelamentos = relationship("parcelamento", primaryjoin="IdeTrab.cpfTrab == foreign(parcelamento.cpf)", back_populates="ideTrab", cascade="all, delete-orphan")
    ajuste_gilrat = relationship("AjusteGilrat", primaryjoin="IdeTrab.cpfTrab == foreign(AjusteGilrat.cpffuncionario)", back_populates="ideTrab", cascade="all, delete-orphan")
    result_calcs = relationship("ResultCalc", primaryjoin="IdeTrab.cpfTrab == foreign(ResultCalc.cpf)", back_populates="ideTrab", cascade="all, delete-orphan")

class CalcTrib(database.Base):
    __tablename__ = "calc_tribs"
    id = Column(Integer, primary_key=True, index=True)
    perRef = Column(String)
    vrBcCpMensal = Column(DECIMAL(14, 2))
    vrBcCp13 = Column(DECIMAL(14, 2))
    vrinss = Column(DECIMAL(14,2))
    vrinss13  = Column(DECIMAL(14,2))

    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id"))
    ideTrab = relationship("IdeTrab", back_populates="calcTribs")
    infoCRContrib = relationship("InfoCRContrib", back_populates="calcTrib", cascade="all, delete-orphan")


class InfoCRContrib(database.Base):
    __tablename__ = "info_cr_contribs"
    id = Column(Integer, primary_key=True, index=True)
    tpCR = Column(Integer)
    vrCR = Column(DECIMAL(14, 2))
    descrRec = Column(String, nullable=True) # Added from frontend

    calc_trib_id = Column(Integer, ForeignKey("calc_tribs.id"))
    calcTrib = relationship("CalcTrib", back_populates="infoCRContrib")


class InfoCRIRRF(database.Base):
    __tablename__ = "info_crirfs"
    id = Column(Integer, primary_key=True, index=True)
    tpCR = Column(Integer)
    vrCR = Column(DECIMAL(14, 2))
    vrCR13 = Column(DECIMAL(14, 2))

    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id"))
    ideTrab = relationship("IdeTrab", back_populates="infoCRIRRFs")

    infoIR = relationship("InfoIR", uselist=False, back_populates="infoCRIRRF", cascade="all, delete-orphan")
    infoRRA = relationship("InfoRRA", uselist=False, back_populates="infoCRIRRF", cascade="all, delete-orphan")
    dedDepen = relationship("DedDepen", uselist=False, back_populates="infoCRIRRF", cascade="all, delete-orphan")
    penAlim = relationship("PenAlim", uselist=False, back_populates="infoCRIRRF", cascade="all, delete-orphan")
    infoProcRet = relationship("InfoProcRet", uselist=False, back_populates="infoCRIRRF", cascade="all, delete-orphan")


class InfoIR(database.Base):
    __tablename__ = "info_irs"
    id = Column(Integer, primary_key=True, index=True)
    vrRendTrib = Column(DECIMAL(14, 2), nullable=True)
    vrRendTrib13 = Column(DECIMAL(14, 2), nullable=True)
    vrRendMoleGrave = Column(DECIMAL(14, 2), nullable=True)
    vrRendMoleGrave13 = Column(DECIMAL(14, 2), nullable=True)
    vrRendIsen65 = Column(DECIMAL(14, 2), nullable=True)
    vrRendIsen65Dec = Column(DECIMAL(14, 2), nullable=True)
    vrJurosMora = Column(DECIMAL(14, 2), nullable=True)
    vrJurosMora13 = Column(DECIMAL(14, 2), nullable=True)
    vlrRendIsenNTrib = Column(DECIMAL(14, 2), nullable=True)
    descRedimentolsenNTrib = Column(String, nullable=True)
    vrPrevOficial = Column(DECIMAL(14, 2), nullable=True)
    vrPrevOficial13 = Column(DECIMAL(14, 2), nullable=True)

    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id"))
    infoCRIRRF = relationship("InfoCRIRRF", back_populates="infoIR")
    rendIsen0561 = relationship("RendIsen0561", uselist=False, back_populates="infoIR", cascade="all, delete-orphan")


class RendIsen0561(database.Base):
    __tablename__ = "rend_isen0561s"
    id = Column(Integer, primary_key=True, index=True)
    vlrDiarias = Column(DECIMAL(14, 2), nullable=True)
    vlrAjudaCusto = Column(DECIMAL(14, 2), nullable=True)
    vlrindResContrato = Column(DECIMAL(14, 2), nullable=True)
    vlrAbonoPec = Column(DECIMAL(14, 2), nullable=True)
    vlrAuxMoradia = Column(DECIMAL(14, 2), nullable=True)

    info_ir_id = Column(Integer, ForeignKey("info_irs.id"))
    infoIR = relationship("InfoIR", back_populates="rendIsen0561")


class InfoRRA(database.Base):
    __tablename__ = "info_rras"
    id = Column(Integer, primary_key=True, index=True)
    descRRA = Column(String, nullable=True)
    qtdMesesRRA = Column(Integer, nullable=True)

    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id"))
    infoCRIRRF = relationship("InfoCRIRRF", back_populates="infoRRA")

    despProcJud = relationship("DespProcJud", uselist=False, back_populates="infoRRA", cascade="all, delete-orphan")
    ideAdv = relationship("IdeAdv", back_populates="infoRRA", cascade="all, delete-orphan") # Can be multiple


class DespProcJud(database.Base):
    __tablename__ = "desp_proc_juds"
    id = Column(Integer, primary_key=True, index=True)
    vlrDespCustas = Column(DECIMAL(14, 2), nullable=True)
    vlrDespAdvogados = Column(DECIMAL(14, 2), nullable=True)

    info_rra_id = Column(Integer, ForeignKey("info_rras.id"))
    infoRRA = relationship("InfoRRA", back_populates="despProcJud")


class IdeAdv(database.Base):
    __tablename__ = "ide_advs"
    id = Column(Integer, primary_key=True, index=True)
    tplnsc = Column('tpInsc', Integer)  # Map tplnsc to database column tpInsc
    nrlnsc = Column(String)
    vlrAdv = Column(DECIMAL(14, 2), nullable=True)

    info_rra_id = Column(Integer, ForeignKey("info_rras.id"))
    infoRRA = relationship("InfoRRA", back_populates="ideAdv")


class DedDepen(database.Base):
    __tablename__ = "ded_depens"
    id = Column(Integer, primary_key=True, index=True)
    tpRend = Column(Integer)
    cpfDep = Column(String)
    vlrDeducao = Column(DECIMAL(14, 2))

    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id"))
    infoCRIRRF = relationship("InfoCRIRRF", back_populates="dedDepen")


class PenAlim(database.Base):
    __tablename__ = "pen_alims"
    id = Column(Integer, primary_key=True, index=True)
    tpRend = Column(Integer)
    cpfDep = Column(String)
    vlrPensao = Column(DECIMAL(14, 2))

    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id"))
    infoCRIRRF = relationship("InfoCRIRRF", back_populates="penAlim")


class InfoProcRet(database.Base):
    __tablename__ = "info_proc_rets"
    id = Column(Integer, primary_key=True, index=True)
    tpProcRet = Column(Integer)
    nrProcRet = Column(String)
    codSusp = Column(String)

    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id"))
    infoCRIRRF = relationship("InfoCRIRRF", back_populates="infoProcRet")
    infoValores = relationship("InfoValores", uselist=False, back_populates="infoProcRet", cascade="all, delete-orphan")


class InfoValores(database.Base):
    __tablename__ = "info_valores"
    id = Column(Integer, primary_key=True, index=True)
    indApuracao = Column(Integer)
    vlrNRetido = Column(DECIMAL(14, 2), nullable=True)
    vlrDepJud = Column(DECIMAL(14, 2), nullable=True)
    vlrCmpAnoCal = Column(DECIMAL(14, 2), nullable=True)
    vlrCmpAnoAnt = Column(DECIMAL(14, 2), nullable=True)
    vlrRendSusp = Column(DECIMAL(14, 2), nullable=True)

    info_proc_ret_id = Column(Integer, ForeignKey("info_proc_rets.id"))
    infoProcRet = relationship("InfoProcRet", back_populates="infoValores")
    dedSusp = relationship("DedSusp", back_populates="infoValores", cascade="all, delete-orphan")


class DedSusp(database.Base):
    __tablename__ = "ded_susps"
    id = Column(Integer, primary_key=True, index=True)
    indTpDeducao = Column(Integer)
    vlrDedSusp = Column(DECIMAL(14, 2), nullable=True)


    info_valores_id = Column(Integer, ForeignKey("info_valores.id"))
    infoValores = relationship("InfoValores", back_populates="dedSusp")
    benefPen = relationship("BenefPen", back_populates="dedSusp", cascade="all, delete-orphan")


class BenefPen(database.Base):
    __tablename__ = "benef_pens"
    id = Column(Integer, primary_key=True, index=True)
    cpfDep = Column(String)
    vlrDepenSusp = Column(DECIMAL(14, 2), nullable=True)


    ded_susp_id = Column(Integer, ForeignKey("ded_susps.id"))
    dedSusp = relationship("DedSusp", back_populates="benefPen")


class InfoIRComplem(database.Base):
    __tablename__ = "info_ir_complems"
    id = Column(Integer, primary_key=True, index=True)
    dtLaudo = Column(Date, nullable=True)

    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id"))
    ideTrab = relationship("IdeTrab", back_populates="infoIRComplem")
    infoDep = relationship("InfoDep", back_populates="infoIRComplem", cascade="all, delete-orphan")


class InfoDep(database.Base):
    __tablename__ = "info_deps"
    id = Column(Integer, primary_key=True, index=True)
    cpfDep = Column(String)
    dtNascto = Column(Date)
    nome = Column(String)
    depIRRF = Column(String)
    tpDep = Column(String(2), ForeignKey("tipo_depen.id"))  
    descrDep = Column(String, nullable=True)

    tipoDepen = relationship("TipoDepen")

    info_ir_complem_id = Column(Integer, ForeignKey("info_ir_complems.id"))
    infoIRComplem = relationship("InfoIRComplem", back_populates="infoDep")

# Models for authentication and other tables from the original file
import enum

class RoleEnum(enum.Enum):
    admin = "admin"
    operador = "operador"
    consulta = "consulta"
    user = "user"

class User(database.Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(Enum(RoleEnum), default=RoleEnum.user)
    disabled = Column(Boolean, default=False)
    force_password_change = Column(Boolean, default=False)

def get_brazil_time():
    """Retorna o horário atual no fuso horário de Brasília"""
    brazil_tz = pytz.timezone('America/Sao_Paulo')
    return datetime.now(brazil_tz)

class UserLog(database.Base):
    __tablename__ = "user_logs"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    timestamp = Column(DateTime, default=get_brazil_time)
    action = Column(String)
    description = Column(String, nullable=True)
    is_permanent = Column(Boolean, default=False)  # Logs permanentes não podem ser deletados

class tabCRPrev(database.Base):
    __tablename__ = "tabCRPrev"
    id = Column(Integer, primary_key=True, index=True)
    tpCRcod = Column(String(6))
    descricaoCR = Column(String(140))

class TipoDepen(database.Base):
    __tablename__ = "tipo_depen"
    id = Column(String(2), primary_key=True, index=True)
    codigo = Column(String(2), nullable=False)
    descricao = Column(String)
    infoDeps = relationship("InfoDep", back_populates="tipoDepen")

class Cnae(database.Base):
    __tablename__ = 'cnae'
    id = Column(Integer, primary_key=True, autoincrement=True)
    codcnae = Column(String(7), nullable=False)
    cnae_org = Column(String(9))
    codfpas = Column(String(3), nullable=False)
    rat = Column(DECIMAL(5, 4), nullable=False)
    descr_ativ = Column(String(200))
    cod_terc = Column(String(4), nullable=False)
    op_simples = Column(String(10))
    mei = Column(String(10))
    tipo = Column(String(40))
    dtinicio = Column(Date)  # Data de início da vigência
    dtfim = Column(Date)     # Data de fim da vigência

class Fpas(database.Base):
    __tablename__ = 'fpas'
    id = Column(Integer, primary_key=True, autoincrement=True)
    codfpas = Column(String(3), nullable=False)
    tipo_contribuicao = Column(String(70), nullable=False)
    percentual = Column(DECIMAL(7, 4), nullable=False)  # Valores até 20.0000
    cod_receita = Column(String(6), nullable=False)
    cod_terc = Column(String(4))
    ini_per = Column(Date)
    fim_per = Column(Date)
    coop = Column(String(1), nullable=False)  # Cooperativa
    ccp = Column(String(1), nullable=False)   # Rural (Folha de Pagamento)
    agro = Column(String(1), nullable=False)  # Agroindústria Dec. 1.146
    dtinicio = Column(Date)  # Data de início da vigência (padrão: 01/01/2013)
    dtfim = Column(Date)     # Data de fim da vigência

class Gilrat(database.Base):
    __tablename__ = 'gilrat'
    codtp = Column(String(2), primary_key=True, nullable=False)
    tpempresa = Column(String(150))
    codreceita = Column(String(7))

class Fae(database.Base):
    __tablename__ = 'fae'
    id = Column(String(2), primary_key=True, nullable=False)
    aliquota = Column(DECIMAL(5, 4), nullable=False)
    descricao = Column(String(100), nullable=False)
    ideEmpregadors = relationship("IdeEmpregador", back_populates="fae")

class AjusteGilrat(database.Base):
    __tablename__ = 'ajuste_gilrat'
    ano = Column(Integer, nullable=False)
    percentual = Column(DECIMAL(5, 4), nullable=False)
    cpffuncionario = Column(String(11), nullable=False)  # FK logica para ide_trabs.cpfTrab (sem constraint fisica - cpfTrab nao e unique)

    ideTrab = relationship("IdeTrab", primaryjoin="IdeTrab.cpfTrab == foreign(AjusteGilrat.cpffuncionario)", back_populates="ajuste_gilrat", viewonly=True)

    __table_args__ = (
        PrimaryKeyConstraint('ano', 'cpffuncionario'),
    )

class CodReceitaINSS(database.Base):
    __tablename__ = 'cod_receita_inss'
    id = Column(String(2), primary_key=True, nullable=False)
    cod_receita = Column(String(6), nullable=False)
    descricao = Column(String(200))

class ResultCalc(database.Base):
    __tablename__ = 'ResultCalc'

    cpf = Column(String, primary_key=True)  # FK lógica para ide_trabs.cpfTrab (sem constraint física - cpfTrab não é unique)
    proceso = Column(String, primary_key=True)
    periodo = Column(Date, primary_key=True)
    codfpas = Column(String(3))  # Código FPAS usado no cálculo
    cod_terc = Column(String(4))  # Código de Terceiros usado no cálculo
    basecal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    basecaldec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insscal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    inssdec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insstotal = Column(DECIMAL(10,2), default=Decimal("0.00"))
    codreceitainss = Column(String(6))
    gilrat = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    codreceitagilrat = Column(String(6))
    contribpatronal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    contribpatrondecreceita = Column(String(6))
    saleduc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    saleducreceita = Column(String(6))
    incra = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    incrareceita = Column(String(6))
    senai = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senaireceita = Column(String(6))
    sesi = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sesireceita = Column(String(6))
    sebrae = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sebraireceita = Column(String(6))
    senac = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senacreceita = Column(String(6))
    sesc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sescreceita = Column(String(6))
    dpc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    dpcreceita = Column(String(6))
    fundaerov = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    fundaerocreceita = Column(String(6))
    sest = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sestreceita = Column(String(6))
    senat = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senatreceita = Column(String(6))
    senar = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senarreceita = Column(String(6))
    sescoop = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sescoopreceita = Column(String(6))

    ideTrab = relationship("IdeTrab", primaryjoin="IdeTrab.cpfTrab == foreign(ResultCalc.cpf)", back_populates="result_calcs", viewonly=True)

    __table_args__ = (
        PrimaryKeyConstraint('cpf', 'proceso', 'periodo', name='pk_cpf_proc_per'),
        Index('idx_cpf_proc_per', 'cpf'),
    )

    def __repr__(self):
        # Função auxiliar para formatar um valor numérico ou retornar 0,00 se for vazio.
        def fmt(value):
            if value is None:
                return '0.00'
            return f'{value:.2f}'

        return (
                f"<ResultCalc(cpf='{self.cpf}', "
                f"processo='{self.proceso}', "
                f"periodo = '{self.periodo.strftime('%Y-%m-%d') if self.periodo else 'N/A'}', "
                f"basecal={fmt(self.basecal)}, "
                f"basecaldec={fmt(self.basecaldec)}, "
                f"insscal={fmt(self.insscal)}, "
                f"inssdec={fmt(self.inssdec)}, "
                f"insstotal={fmt(self.insstotal)}, "
                f"codreceitainss='{self.codreceitainss}', "
                f"gilrat={fmt(self.gilrat)}, "
                f"codreceitagilrat='{self.codreceitagilrat}', "
                f"contribpatronal={fmt(self.contribpatronal)}, "
                f"contribpatrondecreceita='{self.contribpatrondecreceita}', "
                f"saleduc={fmt(self.saleduc)}, "
                f"saleducreceita='{self.saleducreceita}', "
                f"incra={fmt(self.incra)}, "
                f"incrareceita='{self.incrareceita}', "
                f"senai={fmt(self.senai)}, "
                f"senaireceita='{self.senaireceita}', "
                f"sesi={fmt(self.sesi)}, "
                f"sesireceita='{self.sesireceita}', "
                f"sebrae={fmt(self.sebrae)}, "
                f"sebraireceita='{self.sebraireceita}', "
                f"senac={fmt(self.senac)}, "
                f"senacreceita='{self.senacreceita}', "
                f"sesc={fmt(self.sesc)}, "
                f"sescreceita='{self.sescreceita}', "
                f"fundaerov={fmt(self.fundaerov)}, "
                f"fundaerocreceita='{self.fundaerocreceita}', "
                f"dpc='{self.dpc}', "
                f"dpcreceita='{self.dpcreceita}', "
                f"sest={fmt(self.sest)}, "
                f"sestreceita='{self.sestreceita}', "
                f"senat={fmt(self.senat)}, "
                f"senatreceita='{self.senatreceita}', "
                f"senar={fmt(self.senar)}, "
                f"senarreceita='{self.senarreceita}', "
                f"sescoop={fmt(self.sescoop)}, "
                f"sescoopreceita='{self.sescoopreceita}')>")

class parcelamento(database.Base):
    __tablename__ = 'parcelamento'
    parcela = Column(Integer, nullable=False, primary_key=True)
    mesano_pagto = Column(Date, primary_key=True)
    cpf = Column(String, primary_key=True)  # FK lógica para ide_trabs.cpfTrab (sem constraint física - cpfTrab não é unique)
    proceso = Column(String, primary_key=True)
    periodo = Column(Date, primary_key=True)
    basecal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    basecaldec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insscal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    inssdec = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    insstotal = Column(DECIMAL(10,2), default=Decimal("0.00"))
    codreceitainss = Column(String(6))
    gilrat = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    codreceitagilrat = Column(String(6))
    contribpatronal = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    contribpatrondecreceita = Column(String(6))
    saleduc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    saleducreceita = Column(String(6))
    incra = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    incrareceita = Column(String(6))
    senai = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senaireceita = Column(String(6))
    sesi = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sesireceita = Column(String(6))
    sebrae = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sebraireceita = Column(String(6))
    senac = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senacreceita = Column(String(6))
    sesc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sescreceita = Column(String(6))
    dpc = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    dpcreceita = Column(String(6))
    fundaerov = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    fundaerocreceita = Column(String(6))
    sest = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sestreceita = Column(String(6))
    senat = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senatreceita = Column(String(6))
    senar = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    senarreceita = Column(String(6))
    sescoop = Column(DECIMAL(10, 2), default=Decimal("0.00"))
    sescoopreceita = Column(String(6))

    ideTrab = relationship("IdeTrab", primaryjoin="IdeTrab.cpfTrab == foreign(parcelamento.cpf)", back_populates="parcelamentos", viewonly=True)

    __table_args__ = (
        PrimaryKeyConstraint('parcela', 'mesano_pagto', 'cpf', 'proceso', 'periodo', name='pk_parcela_mesano_pagto_cpf_proc_per'),
        Index('idx_parcela_mesano_pagto_cpf_proc_per', 'cpf'),
    )

    def __repr__(self):
        # Função auxiliar para formatar um valor numérico ou retornar 0,00 se for vazio.
        def fmt(value):
            if value is None:
                return '0.00'
            return f'{value:.2f}'

        return (
                f"<ResultCalc("
                f"mesano_pagto={self.mesano_pagto.strftime('%Y-%m')}"
                f"cpf='{self.cpf}', "
                f"processo='{self.proceso}', "
                f"periodo = '{self.periodo.strftime('%Y-%m-%d') if self.periodo else 'N/A'}', "
                f"basecal={fmt(self.basecal)}, "
                f"basecaldec={fmt(self.basecaldec)}, "
                f"insscal={fmt(self.insscal)}, "
                f"inssdec={fmt(self.inssdec)}, "
                f"insstotal={fmt(self.insstotal)}, "
                f"codreceitainss='{self.codreceitainss}', "
                f"gilrat={fmt(self.gilrat)}, "
                f"codreceitagilrat='{self.codreceitagilrat}', "
                f"contribpatronal={fmt(self.contribpatronal)}, "
                f"contribpatrondecreceita='{self.contribpatrondecreceita}', "
                f"saleduc={fmt(self.saleduc)}, "
                f"saleducreceita='{self.saleducreceita}', "
                f"incra={fmt(self.incra)}, "
                f"incrareceita='{self.incrareceita}', "
                f"senai={fmt(self.senai)}, "
                f"senaireceita='{self.senaireceita}', "
                f"sesi={fmt(self.sesi)}, "
                f"sesireceita='{self.sesireceita}', "
                f"sebrae={fmt(self.sebrae)}, "
                f"sebraireceita='{self.sebraireceita}', "
                f"senac={fmt(self.senac)}, "
                f"senacreceita='{self.senacreceita}', "
                f"sesc={fmt(self.sesc)}, "
                f"sescreceita='{self.sescreceita}', "
                f"dpc={fmt(self.dpc)}', "
                f"dpcreceita='{self.dpcreceita}', "
                f"fundaerov={fmt(self.fundaerov)}, "
                f"fundaerocreceita='{self.fundaerocreceita}', "
                f"sest={fmt(self.sest)}, "
                f"sestreceita='{self.sestreceita}', "
                f"senat={fmt(self.senat)}, "
                f"senatreceita='{self.senatreceita}', "
                f"senar={fmt(self.senar)}, "
                f"senarreceita='{self.senarreceita}', "
                f"sescoop={fmt(self.sescoop)}, "
                f"sescoopreceita='{self.sescoopreceita}')>")
class ReposWebService(database.Base):
    __tablename__ = "repos_web_service"
    id = Column(Integer, primary_key=True, index=True)
    cnpjEmpr = Column(String, nullable=True)
    cpfTrab = Column(String, index=True)
    processo = Column(String)
    tipo = Column(String)  # E = Envio, R = Retificação, D = Exclusão
    nrorecibo = Column(String)
    protocolo = Column(String, nullable=True)  # Protocolo de envio do eSocial
    dtenvio = Column(DateTime, default=datetime.now)
    dtrecep = Column(DateTime, nullable=True)
    status = Column(String)  # S = Sucesso, R = Rejeitado
    ocorr = Column(String(300))  # Crítica do arquivo
    xml_path = Column(String, nullable=True)  # Caminho do arquivo XML gerado
    evento_id = Column(String, nullable=True)  # ID do evento eSocial
    
    # Relacionamento com retorno S-5501
    retorno_s5501 = relationship("RetornoS5501", back_populates="repos_webservice", uselist=False)

class Certificado(database.Base):
    """Armazena informações do certificado digital A1"""
    __tablename__ = "certificados"
    id = Column(Integer, primary_key=True, index=True)
    cnpj = Column(String, index=True)  # CNPJ do empregador (se PJ titular)
    nome_titular = Column(String)  # Nome do titular do certificado
    arquivo_path = Column(String)  # Caminho do arquivo .pfx
    senha_hash = Column(String)  # Hash da senha (DEPRECATED - usar senha_encrypted)
    senha_encrypted = Column(String)  # Senha criptografada (descriptografável)
    validade = Column(DateTime)  # Data de validade do certificado
    emissor = Column(String)  # Autoridade certificadora
    numero_serie = Column(String, unique=True)  # Número de série do certificado
    ativo = Column(Boolean, default=True)  # Se é o certificado ativo
    upload_em = Column(DateTime, default=datetime.now)
    upload_por = Column(String)  # Username de quem fez upload
    
    # NOVOS CAMPOS - Gestão de Procurações (Fev/2026)
    cpf_titular = Column(String, index=True)  # CPF do titular (extraído do certificado)
    tipo_titular = Column(String, default='PF')  # 'PF' ou 'PJ' (pessoa física ou jurídica)
    
    # Relationship com procurações eletrônicas (1:N)
    procuracoes = relationship("ProcuracaoEletronica", back_populates="certificado", cascade="all, delete-orphan")

class ProcuracaoEletronica(database.Base):
    """Armazena procurações eletrônicas do eSocial vinculadas a um certificado"""
    __tablename__ = "procuracoes_eletronicas"
    
    id = Column(Integer, primary_key=True, index=True)
    certificado_id = Column(Integer, ForeignKey('certificados.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # OUTORGANTE (quem dá a procuração - empresa/pessoa)
    cnpj_cpf_outorgante = Column(String, nullable=False, index=True)  # CNPJ ou CPF
    nome_outorgante = Column(String)  # Razão Social ou Nome
    tipo_outorgante = Column(String, default='PJ')  # 'PF' ou 'PJ'
    
    # DADOS DA PROCURAÇÃO
    numero_procuracao = Column(String, unique=True, index=True)  # ID/Número da procuração no eSocial
    data_inicio = Column(Date)  # Início da validade
    data_fim = Column(Date)  # Fim da validade
    tipos_eventos_autorizados = Column(String)  # JSON: ["S-1000", "S-2500", "S-2501", ...]
    nivel_acesso = Column(String)  # Nível de permissão (se aplicável)
    status = Column(String, default='ativa')  # ativa, revogada, expirada, pendente
    
    # CONTROLE
    validada_em = Column(DateTime)  # Última validação no eSocial
    criada_em = Column(DateTime, default=datetime.now)
    atualizada_em = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationship
    certificado = relationship("Certificado", back_populates="procuracoes")
    
    def __repr__(self):
        return f"<ProcuracaoEletronica(id={self.id}, outorgante={self.cnpj_cpf_outorgante}, status={self.status})>"

class RetornoS5501(database.Base):
    '''Armazena dados do retorno S-5501 (evtTribProcTrab)'''
    __tablename__ = 'retorno_s5501'
    
    id = Column(Integer, primary_key=True, index=True)
    repos_webservice_id = Column(Integer, ForeignKey('repos_web_service.id'), nullable=False)
    nr_rec_arq_base = Column(String)
    tp_insc = Column(Integer)
    nr_insc = Column(String)
    nr_proc_trab = Column(String)
    per_apur = Column(String)
    total_periodos = Column(Integer, default=0)
    total_contribuicoes = Column(Integer, default=0)
    total_irrf = Column(Integer, default=0)
    valor_total_contrib = Column(DECIMAL(14, 2), default=0.00)
    valor_total_irrf = Column(DECIMAL(14, 2), default=0.00)
    valor_total_geral = Column(DECIMAL(14, 2), default=0.00)
    xml_path = Column(String)
    dt_processamento = Column(DateTime, default=datetime.now)
    
    repos_webservice = relationship('ReposWebService', back_populates='retorno_s5501')
    tributos = relationship('RetornoS5501Tributo', back_populates='retorno', cascade='all, delete-orphan')
    irrf_list = relationship('RetornoS5501IRRF', back_populates='retorno', cascade='all, delete-orphan')


class RetornoS5501Tributo(database.Base):
    '''Tributos por período do retorno S-5501'''
    __tablename__ = 'retorno_s5501_tributos'
    
    id = Column(Integer, primary_key=True, index=True)
    retorno_s5501_id = Column(Integer, ForeignKey('retorno_s5501.id', ondelete='CASCADE'), nullable=False)
    per_ref = Column(String, nullable=False)
    
    retorno = relationship('RetornoS5501', back_populates='tributos')
    contribuicoes = relationship('RetornoS5501Contrib', back_populates='tributo', cascade='all, delete-orphan')


class RetornoS5501Contrib(database.Base):
    '''Contribuições sociais do retorno S-5501'''
    __tablename__ = 'retorno_s5501_contrib'
    
    id = Column(Integer, primary_key=True, index=True)
    tributo_id = Column(Integer, ForeignKey('retorno_s5501_tributos.id', ondelete='CASCADE'), nullable=False)
    tp_cr = Column(String, nullable=False)
    vr_cr = Column(DECIMAL(14, 2), nullable=False)
    
    tributo = relationship('RetornoS5501Tributo', back_populates='contribuicoes')


class RetornoS5501IRRF(database.Base):
    '''IRRF do retorno S-5501'''
    __tablename__ = 'retorno_s5501_irrf'
    
    id = Column(Integer, primary_key=True, index=True)
    retorno_s5501_id = Column(Integer, ForeignKey('retorno_s5501.id', ondelete='CASCADE'), nullable=False)
    tp_cr = Column(String, nullable=False)
    vr_cr = Column(DECIMAL(14, 2), nullable=False)
    
    # InfoIR
    vr_juros_mora = Column(DECIMAL(14, 2))
    vr_juros_mora_13 = Column(DECIMAL(14, 2))
    vr_prev_oficial = Column(DECIMAL(14, 2))
    vr_prev_oficial_13 = Column(DECIMAL(14, 2))
    vr_rend_trib = Column(DECIMAL(14, 2))
    
    # InfoRRA
    desc_rra = Column(String)
    qtd_meses_rra = Column(Integer)
    vlr_desp_advogados = Column(DECIMAL(14, 2))
    vlr_desp_custas = Column(DECIMAL(14, 2))
    
    retorno = relationship('RetornoS5501', back_populates='irrf_list')


# ============================================
# TABELAS DE PARCELAMENTO IRRF
# ============================================

class ParcelamentoCRIRRF(database.Base):
    """Tabela de parcelamento para InfoCRIRRF (info_crirfsP)"""
    __tablename__ = "info_crirfs_p"
    
    id = Column(Integer, primary_key=True, index=True)
    nro_parcela = Column(Integer, nullable=False)  # Número da parcela (1, 2, 3...)
    per_apur_pgto = Column(String, nullable=False)  # Período de apuração/pagamento (MM/YYYY)
    tipo_parcelamento = Column(String, nullable=False)  # 'art916' ou 'judicial'
    
    # Campos herdados de InfoCRIRRF
    tpCR = Column(Integer)
    vrCR = Column(DECIMAL(14, 2))
    vrCR13 = Column(DECIMAL(14, 2))
    
    # Relacionamentos
    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id", ondelete="CASCADE"))
    infoCRIRRF = relationship("InfoCRIRRF", backref="parcelas")
    
    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id", ondelete="CASCADE"))
    ideTrab = relationship("IdeTrab", backref="parcelamentos_crirrf")
    
    created_at = Column(String, nullable=True)  # Data de criação


class ParcelamentoIR(database.Base):
    """Tabela de parcelamento para InfoIR (info_irsP)"""
    __tablename__ = "info_irs_p"
    
    id = Column(Integer, primary_key=True, index=True)
    nro_parcela = Column(Integer, nullable=False)  # Número da parcela (1, 2, 3...)
    per_apur_pgto = Column(String, nullable=False)  # Período de apuração/pagamento (MM/YYYY)
    tipo_parcelamento = Column(String, nullable=False)  # 'art916' ou 'judicial'
    
    # Campos herdados de InfoIR
    vrRendTrib = Column(DECIMAL(14, 2), nullable=True)
    vrRendTrib13 = Column(DECIMAL(14, 2), nullable=True)
    vrRendMoleGrave = Column(DECIMAL(14, 2), nullable=True)
    vrRendMoleGrave13 = Column(DECIMAL(14, 2), nullable=True)
    vrRendIsen65 = Column(DECIMAL(14, 2), nullable=True)
    vrRendIsen65Dec = Column(DECIMAL(14, 2), nullable=True)
    vrJurosMora = Column(DECIMAL(14, 2), nullable=True)
    vrJurosMora13 = Column(DECIMAL(14, 2), nullable=True)
    vlrRendIsenNTrib = Column(DECIMAL(14, 2), nullable=True)
    descRedimentolsenNTrib = Column(String, nullable=True)
    vrPrevOficial = Column(DECIMAL(14, 2), nullable=True)
    vrPrevOficial13 = Column(DECIMAL(14, 2), nullable=True)
    
    # Relacionamentos
    info_ir_id = Column(Integer, ForeignKey("info_irs.id", ondelete="CASCADE"))
    infoIR = relationship("InfoIR", backref="parcelas")
    
    info_crirrf_id = Column(Integer, ForeignKey("info_crirfs.id", ondelete="CASCADE"))
    infoCRIRRF = relationship("InfoCRIRRF", backref="parcelas_ir")
    
    ide_trab_id = Column(Integer, ForeignKey("ide_trabs.id", ondelete="CASCADE"))
    ideTrab = relationship("IdeTrab", backref="parcelamentos_ir")
    
    created_at = Column(String, nullable=True)  # Data de criação


# ==================== TABELAS DE CORREÇÃO MONETÁRIA (SELIC + MULTA) ====================

class TaxaSelicHistorico(database.Base):
    """
    Tabela para armazenar histórico de taxas SELIC mensais
    Fonte: Banco Central do Brasil (API SGS - Série 11)
    """
    __tablename__ = 'taxa_selic_historico'
    
    mes_ano = Column(Date, primary_key=True, comment="Primeiro dia do mês (ex: 2023-10-01)")
    taxa_mensal = Column(DECIMAL(10, 6), nullable=False, comment="Taxa SELIC mensal em % (ex: 1.008300)")
    taxa_anual = Column(DECIMAL(10, 6), nullable=True, comment="Taxa SELIC anual em % (ex: 12.750000)")
    fonte = Column(String(50), default="BACEN", comment="Origem: BACEN, Manual")
    atualizado_em = Column(DateTime, default=datetime.utcnow)
    observacao = Column(String, nullable=True)
    
    def __repr__(self):
        return f"<TaxaSelic {self.mes_ano.strftime('%m/%Y')}: {self.taxa_mensal}%>"


class LancManuCorrec(database.Base):
    """
    Correções monetárias para lançamentos manuais (CalcTrib + InfoCRContrib)
    """
    __tablename__ = 'lanc_manu_correc'
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    calc_trib_id = Column(Integer, ForeignKey('calc_tribs.id', ondelete='CASCADE'))
    info_cr_contrib_id = Column(Integer, ForeignKey('info_cr_contribs.id', ondelete='CASCADE'))
    evt_cont_proc_id = Column(Integer, ForeignKey('evt_cont_procs.id', ondelete='CASCADE'))
    
    # Dados de referência
    perRef = Column(String, comment="Período de referência (competência)")
    perApurPgto = Column(String, comment="Período de apuração/pagamento")
    vrCR_original = Column(DECIMAL(14, 2), comment="Valor original do tributo")
    
    # Resultados do cálculo
    vencimento_original = Column(Date, comment="Data de vencimento (dia 20 do mês seguinte)")
    percentual_selic = Column(DECIMAL(10, 6), comment="% SELIC acumulado")
    dias_atraso = Column(Integer, comment="Dias entre vencimento e pagamento")
    multa_percentual = Column(DECIMAL(10, 6), comment="% de multa de mora (máx 20%)")
    
    valor_juros = Column(DECIMAL(14, 2), comment="Valor dos juros SELIC")
    valor_multa = Column(DECIMAL(14, 2), comment="Valor da multa (calculada, não aplicada)")
    vrCR_atualizado = Column(DECIMAL(14, 2), comment="Valor atualizado (original + juros)")
    
    # Flags
    multa_aplicada = Column(Boolean, default=False, comment="Se multa foi incluída no total")
    
    # Timestamps
    calculado_em = Column(DateTime, default=datetime.utcnow)
    recalculado_em = Column(DateTime, nullable=True)
    
    # Relationships
    calcTrib = relationship("CalcTrib", backref="correcoes")
    infoCRContrib = relationship("InfoCRContrib", backref="correcoes")
    evtContProc = relationship("EvtContProc", backref="correcoes_manual")
    
    def __repr__(self):
        return f"<LancManuCorrec {self.perRef} - R$ {self.vrCR_atualizado}>"


class CalcAuto100Correc(database.Base):
    """
    Correções monetárias para cálculo automático 100% (todos CalcTrib de um processo)
    Header da correção - detalhes em CalcAuto100CorrecDetalhe
    """
    __tablename__ = 'calcAuto100_correc'
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key
    evt_cont_proc_id = Column(Integer, ForeignKey('evt_cont_procs.id', ondelete='CASCADE'), unique=True)
    
    # Dados de referência (duplicados para facilitar consultas)
    cpf = Column(String, comment="CPF do trabalhador")
    proceso = Column(String, comment="Número do processo")
    periodo = Column(Date, comment="Período de referência")
    perApurPgto = Column(String, comment="Período de apuração/pagamento")
    vencimento_original = Column(Date, comment="Data de vencimento original")
    
    # Totalizadores
    total_tributos = Column(Integer, default=0, comment="Quantidade de tributos processados")
    total_principal = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_juros = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_multa = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_atualizado = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    
    # Flags
    multa_aplicada = Column(Boolean, default=False, comment="Se multa foi aplicada no cálculo")
    
    # Timestamps
    calculado_em = Column(DateTime, default=datetime.utcnow)
    recalculado_em = Column(DateTime, nullable=True)
    
    # Observações
    observacoes = Column(String, nullable=True)
    
    # Relationships
    evtContProc = relationship("EvtContProc", backref="correcoes_auto100")
    detalhes = relationship("CalcAuto100CorrecDetalhe", back_populates="correcao_auto100", cascade="all, delete-orphan", lazy='joined')
    
    def __repr__(self):
        return f"<CalcAuto100Correc Processo {self.evt_cont_proc_id} - R$ {self.total_atualizado}>"


class CalcAuto100CorrecDetalhe(database.Base):
    """
    Detalhamento de correção para cada CalcTrib do processo
    """
    __tablename__ = 'calcAuto100_correc_detalhes'
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    calc_auto100_correc_id = Column(Integer, ForeignKey('calcAuto100_correc.id', ondelete='CASCADE'))
    calc_trib_id = Column(Integer, ForeignKey('calc_tribs.id', ondelete='CASCADE'))
    info_cr_contrib_id = Column(Integer, ForeignKey('info_cr_contribs.id', ondelete='CASCADE'))
    
    # Identificação da contribuição
    tipo_contribuicao = Column(String, comment="Tipo de contribuição (tpCR)")
    codigo_receita = Column(String, comment="Código da receita")  # FK lógica para tabCRPrev.tpCRcod (sem constraint - tpCRcod não é unique)
    valor_base = Column(DECIMAL(14, 2), comment="Valor base do cálculo")
    
    # Dados de referência
    perRef = Column(String, comment="Período de referência (competência)")
    perApurPgto = Column(String, comment="Período de apuração/pagamento")
    vrCR_original = Column(DECIMAL(14, 2), comment="Valor original do tributo")
    
    # Resultados do cálculo
    vencimento_original = Column(Date, comment="Data de vencimento")
    percentual_selic = Column(DECIMAL(10, 6), comment="% SELIC acumulado")
    dias_atraso = Column(Integer, comment="Dias de atraso")
    multa_percentual = Column(DECIMAL(10, 6), comment="% de multa de mora")
    
    valor_juros = Column(DECIMAL(14, 2), comment="Valor dos juros SELIC")
    valor_multa = Column(DECIMAL(14, 2), comment="Valor da multa")
    vrCR_atualizado = Column(DECIMAL(14, 2), comment="Valor atualizado (original + juros)")
    
    # Origem do cálculo
    origem_calculo = Column(String(20), comment="'manual' ou 'automatico'")
    
    # Relationships
    correcao_auto100 = relationship("CalcAuto100Correc", back_populates="detalhes")
    calcTrib = relationship("CalcTrib", backref="correcoes_auto100_detalhes")
    infoCRContrib = relationship("InfoCRContrib", backref="correcoes_auto100_detalhes")
    tabCRPrev = relationship("tabCRPrev", primaryjoin="tabCRPrev.tpCRcod == foreign(CalcAuto100CorrecDetalhe.codigo_receita)", viewonly=True, backref="correcoes_auto100_detalhes")
    
    def __repr__(self):
        return f"<Detalhe CalcTrib {self.calc_trib_id}: R$ {self.vrCR_atualizado}>"


class CalcAutoParcCorrec(database.Base):
    """
    Correções monetárias para parcelamentos (tabela parcelamento)
    Header da correção - detalhes em CalcAutoParcCorrecDetalhe
    """
    __tablename__ = 'calcAutoParc_correc'
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys (composite key do parcelamento)
    parcela = Column(Integer)
    mesano_pagto = Column(Date)
    cpf = Column(String)  # FK lógica para ide_trabs.cpfTrab (sem constraint física - cpfTrab não é unique)
    proceso = Column(String)
    periodo = Column(Date)
    
    evt_cont_proc_id = Column(Integer, ForeignKey('evt_cont_procs.id', ondelete='CASCADE'))
    
    # Dados de referência
    vencimento_original = Column(Date)
    
    # Totalizadores
    total_principal = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_juros = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_multa = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    total_atualizado = Column(DECIMAL(14, 2), default=Decimal("0.00"))
    
    # Timestamps
    calculado_em = Column(DateTime, default=datetime.utcnow)
    recalculado_em = Column(DateTime, nullable=True)
    
    # Relationships
    ideTrab = relationship("IdeTrab", primaryjoin="IdeTrab.cpfTrab == foreign(CalcAutoParcCorrec.cpf)", backref="correcoes_parcelamento", viewonly=True)
    evtContProc = relationship("EvtContProc", backref="correcoes_parcelamento")
    detalhes = relationship("CalcAutoParcCorrecDetalhe", back_populates="correcao", cascade="all, delete-orphan")
    
    # Constraints
    __table_args__ = (
        ForeignKeyConstraint(
            ['parcela', 'mesano_pagto', 'cpf', 'proceso', 'periodo'],
            ['parcelamento.parcela', 'parcelamento.mesano_pagto', 'parcelamento.cpf', 
             'parcelamento.proceso', 'parcelamento.periodo'],
            ondelete='CASCADE'
        ),
        Index('idx_autoparc_parcela_cpf', 'parcela', 'cpf'),
    )
    
    def __repr__(self):
        return f"<CalcAutoParcCorrec Parc.{self.parcela}/{self.mesano_pagto} - R$ {self.total_atualizado}>"


class CalcAutoParcCorrecDetalhe(database.Base):
    """
    Detalhamento de correção de parcelamento por tipo de contribuição
    """
    __tablename__ = 'calcAutoParc_correc_detalhes'
    
    id = Column(Integer, primary_key=True, index=True)
    correc_id = Column(Integer, ForeignKey('calcAutoParc_correc.id', ondelete='CASCADE'))
    
    # Tipo de contribuição
    tipo_contribuicao = Column(String(150))  # Valores até 99 chars no SQLite
    codigo_receita = Column(String(6))  # FK lógica para tabCRPrev.tpCRcod (sem constraint - tpCRcod não é unique)
    
    # Valores
    valor_base = Column(DECIMAL(14, 2))
    percentual_selic = Column(DECIMAL(10, 6))
    dias_atraso = Column(Integer)
    multa_percentual = Column(DECIMAL(10, 6))
    
    valor_juros = Column(DECIMAL(14, 2))
    valor_multa = Column(DECIMAL(14, 2))
    valor_atualizado = Column(DECIMAL(14, 2))
    
    # Relationship
    correcao = relationship("CalcAutoParcCorrec", back_populates="detalhes")
    tabCRPrev = relationship("tabCRPrev", primaryjoin="tabCRPrev.tpCRcod == foreign(CalcAutoParcCorrecDetalhe.codigo_receita)", viewonly=True, backref="correcoes_parc_detalhes")
    
    def __repr__(self):
        return f"<DetalheParcela {self.tipo_contribuicao}: R$ {self.valor_atualizado}>"


# ===================================================================
# MODELOS S-2500 E CACHE SERPRO
# ===================================================================


class S2500Processo(database.Base):
    """Processo Trabalhista S-2500 — substitui s2500_drafts.
    Armazena APENAS dados de identificação e status do processo.
    Dados de envio/XML/retorno ficam em S2500ReposWebService.
    """
    __tablename__ = "s2500_processos"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf_trab = Column(String(11), index=True)
    nm_trab = Column(String(200))
    nr_proc_trab = Column(String(50), index=True)
    nr_insc = Column(String(14), index=True)
    status = Column(String(20), default="rascunho", index=True)
    periodos = Column(Integer, nullable=True)
    username = Column(String(100), index=True)
    company_id = Column(String(100), nullable=True, index=True)
    employee_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class S2500ReposWebService(database.Base):
    """Repositório de envios S-2500 — espelhado do repos_web_service do S-2501.
    Armazena XML gerado, assinatura, envio, retorno, consulta e S-5501.
    Separado do S2500Processo (que só tem dados do processo).
    """
    __tablename__ = "s2500_repos_web_service"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)

    # === Campos base (espelho repos_web_service S-2501) ===
    cnpjEmpr = Column(String, nullable=True)
    cpfTrab = Column(String, nullable=True, index=True)
    nr_proc_trab = Column(String, nullable=True)      # nrProcTrab (= processo no S-2501)
    tipo = Column(String, nullable=True)              # E=Envio, R=Retificação, D=Exclusão
    nrorecibo = Column(String, nullable=True)
    protocolo = Column(String, nullable=True)
    dtenvio = Column(DateTime, nullable=True)
    dtrecep = Column(DateTime, nullable=True)
    status_envio = Column(String, nullable=True)      # S=Sucesso, R=Rejeitado, P=Pendente
    ocorr = Column(String(300), nullable=True)
    xml_path = Column(String(500), nullable=True)
    evento_id = Column(String, nullable=True)

    # === XML gerado/assinado ===
    xml_gerado = Column(Text, nullable=True)
    xml_assinado = Column(Text, nullable=True)
    xml_raw_path = Column(String(500), nullable=True)

    # === Assinatura ===
    signed_at = Column(DateTime, nullable=True)
    signed_by = Column(String(100), nullable=True)
    certificado_usado = Column(String(200), nullable=True)

    # === Envio ===
    sent_at = Column(DateTime, nullable=True)
    sent_by = Column(String(100), nullable=True)
    ambiente = Column(String(50), nullable=True)

    # === Retorno ===
    xml_retorno = Column(Text, nullable=True)
    ocorrencias = Column(Text, nullable=True)          # JSON
    retorno_completo = Column(Text, nullable=True)     # JSON
    dh_recepcao = Column(String(100), nullable=True)
    descricao_resposta = Column(String(500), nullable=True)
    retorno_path = Column(String(500), nullable=True)
    nr_rec_arq_base = Column(String(200), nullable=True)

    # === Erros de envio ===
    send_error = Column(Text, nullable=True)
    send_attempted_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    error_at = Column(DateTime, nullable=True)

    # === Consulta resultado ===
    consulta_status = Column(String(50), nullable=True)
    consulta_codigo = Column(String(50), nullable=True)
    consulta_descricao = Column(Text, nullable=True)
    consulta_at = Column(DateTime, nullable=True)
    consulta_erro = Column(Text, nullable=True)
    esocial_response = Column(Text, nullable=True)
    esocial_protocol = Column(String(200), nullable=True)

    # === S-5501 retorno ===
    s5501_xml = Column(Text, nullable=True)
    s5501_path = Column(String(500), nullable=True)
    s5501_baixado_em = Column(DateTime, nullable=True)
    recibos = Column(Text, nullable=True)              # JSON array

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    processo_ref = relationship("S2500Processo", backref="repos_envios")


# S2500Draft REMOVIDO — legado, dados migrados para S2500Processo + tabelas normalizadas.
# Tabela s2500_drafts mantida no DB apenas para histórico (não mapeada pelo ORM).


class SerproCacheCNPJ(database.Base):
    """Cache SERPRO CNPJ"""
    __tablename__ = "serpro_cache_cnpj"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)  # JSON
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    cached_by = Column(String(100), nullable=True)
    source = Column(String(50), default="SERPRO_API")


class SerproCacheCPF(database.Base):
    """Cache SERPRO CPF"""
    __tablename__ = "serpro_cache_cpf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)  # JSON
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    cached_by = Column(String(100), nullable=True)


class SerproCacheSimples(database.Base):
    """Cache SERPRO Simples Nacional"""
    __tablename__ = "serpro_cache_simples"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)  # JSON
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    cached_by = Column(String(100), nullable=True)


class SerproCacheCAEPF(database.Base):
    """Cache SERPRO CAEPF"""
    __tablename__ = "serpro_cache_caepf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)  # JSON
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    cached_by = Column(String(100), nullable=True)


class S2500WorkerCache(database.Base):
    """Cache workers S-2500 → S-2501"""
    __tablename__ = "s2500_worker_cache"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), nullable=False, index=True)
    company_id = Column(String(100), nullable=True, index=True)
    nr_proc_trab = Column(String(50), nullable=True, index=True)
    nm_trab = Column(String(200), nullable=True)
    dt_nascto = Column(String(10), nullable=True)
    nr_insc = Column(String(14), nullable=True)
    worker_data = Column(Text, nullable=True)  # JSON
    cod_categ = Column(String(10), nullable=True)
    tp_contr = Column(String(10), nullable=True)
    ind_contr = Column(String(10), nullable=True)
    matricula = Column(String(50), nullable=True)
    dt_inicio = Column(String(10), nullable=True)
    tp_trib = Column(String(10), nullable=True)
    origem = Column(String(10), nullable=True)
    nr_insc_empregador = Column(String(14), nullable=True)
    source = Column(String(50), nullable=True)
    processo_id = Column("draft_id", String(50), nullable=True)  # renamed from draft_id, DB column kept for compat
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
    expires_at = Column(DateTime, nullable=True)
    __table_args__ = (UniqueConstraint('cpf', 'company_id', name='uq_cpf_company'),)


class CPFConsultaExtra(database.Base):
    """Cache consultas extras CAEPF+Simples"""
    __tablename__ = "cpf_consultas_extras"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    caepf = Column(Text, nullable=True)  # JSON
    simples_nacional = Column(Text, nullable=True)  # JSON
    consultado_em = Column(DateTime, nullable=True)
    cache_valido_ate = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# EsocialEvent REMOVIDO — legado, nunca teve registros.
# Envios S-2500 são rastreados via S2500ReposWebService (mesmo padrão do S-2501).


# ============================================================================
# TABELAS NORMALIZADAS S-2500 (Processo Trabalhista)
# Estrutura espelha XSD evtProcTrab - separadas da S-2501
# ============================================================================

class S2500IdeEvento(database.Base):
    """S-2500 > ideEvento - Identificação do evento"""
    __tablename__ = "s2500_ide_evento"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    indRetif = Column(String(1))       # 1=Original, 2=Retificação
    nrRecibo = Column(String(40))      # Obrigatório se indRetif=2
    tpAmb = Column(String(1))          # 1=Produção, 2=Produção restrita
    procEmi = Column(String(2))        # 1,2,3,4,22
    verProc = Column(String(20))       # Versão processo emissão

    processo = relationship("S2500Processo", backref="ide_evento_s2500")


class S2500IdeEmpregador(database.Base):
    """S-2500 > ideEmpregador - Identificação do empregador"""
    __tablename__ = "s2500_ide_empregador"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    tpInsc = Column(String(1))         # 1=CNPJ, 2=CPF
    nrInsc = Column(String(14))        # CNPJ/CPF
    # ideResp (condicional)
    ideResp_tpInsc = Column(String(1), nullable=True)
    ideResp_nrInsc = Column(String(14), nullable=True)
    ideResp_dtAdmRespDir = Column(String(10), nullable=True)  # Data admissão responsável direto
    ideResp_matRespDir = Column(String(30), nullable=True)    # Matrícula no responsável direto

    processo = relationship("S2500Processo", backref="ide_empregador_s2500")


class S2500InfoProcesso(database.Base):
    """S-2500 > infoProcesso - Dados do processo trabalhista"""
    __tablename__ = "s2500_info_processo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    origem = Column(String(1))             # 1=Processo Judicial, 2=Demanda submetida à CCP/NINTER
    nrProcTrab = Column(String(50), index=True)
    obsProcTrab = Column(Text, nullable=True)
    # infoProcJud (se origem=1)
    dtSent = Column(String(10), nullable=True)     # Data da sentença
    ufVara = Column(String(2), nullable=True)       # UF da Vara
    codMunic = Column(String(7), nullable=True)     # Código do município
    idVara = Column(String(4), nullable=True)       # Identificação da Vara
    # infoCCP (se origem=2)
    dtCCP = Column(String(10), nullable=True)
    tpCCP = Column(String(1), nullable=True)
    cnpjCCP = Column(String(14), nullable=True)

    processo = relationship("S2500Processo", backref="info_processo_s2500")


class S2500IdeTrab(database.Base):
    """S-2500 > ideTrab - Identificação do trabalhador"""
    __tablename__ = "s2500_ide_trab"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    cpfTrab = Column(String(11), nullable=False, index=True)
    nmTrab = Column(String(200))
    dtNascto = Column(String(10))

    ideSeqTrab = Column(Integer, nullable=True)   # Nº sequencial do trabalhador (se múltiplos S-2500 p/ mesmo CPF)

    # Relacionamentos
    processo = relationship("S2500Processo", backref="ide_trab_s2500")
    contratos = relationship("S2500InfoContr", back_populates="trabalhador", cascade="all, delete-orphan")


class S2500InfoContr(database.Base):
    """S-2500 > ideTrab > infoContr - Informações do contrato"""
    __tablename__ = "s2500_info_contr"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    ide_trab_id = Column(Integer, ForeignKey("s2500_ide_trab.id", ondelete="CASCADE"), nullable=False)
    tpContr = Column(String(1))             # 1-7 (tipo do contrato)
    indContr = Column(String(1))            # S/N (contrato reconhecido?)
    indUnic = Column(String(1), nullable=True)      # S/N (indicativo de contrato único)
    dtAdmOrig = Column(String(10), nullable=True)
    indReint = Column(String(1), nullable=True)     # S/N
    indCateg = Column(String(1), nullable=True)
    indNatAtiv = Column(String(1), nullable=True)
    indMotDeslig = Column(String(1), nullable=True)
    matricula = Column(String(30), nullable=True)
    codCateg = Column(String(3), nullable=True)      # Código da categoria
    dtInicio = Column(String(10), nullable=True)
    # infoCompl
    codCBO = Column(String(6), nullable=True)
    natAtividade = Column(String(1), nullable=True)
    # infoVinc
    tpRegTrab = Column(String(1), nullable=True)
    tpRegPrev = Column(String(1), nullable=True)
    dtAdm = Column(String(10), nullable=True)
    tmpParc = Column(String(1), nullable=True)
    # duracao
    dur_tpContr = Column(String(1), nullable=True)
    dur_dtTerm = Column(String(10), nullable=True)
    dur_clauAssec = Column(String(1), nullable=True)
    dur_objDet = Column(String(200), nullable=True)
    # infoDeslig
    dtDeslig = Column(String(10), nullable=True)
    mtvDeslig = Column(String(2), nullable=True)
    mtvDesligTSV = Column(String(2), nullable=True)  # Tabela 25 - motivo desligamento TSVE
    dtProjFimAPI = Column(String(10), nullable=True)
    pensAlim = Column(String(1), nullable=True)
    percAliment = Column(String(10), nullable=True)
    vrAlim = Column(String(20), nullable=True)
    # sucessaoVinc (4 campos)
    sucessaoVinc_tpInsc = Column(String(1), nullable=True)
    sucessaoVinc_nrInsc = Column(String(14), nullable=True)
    sucessaoVinc_matricAnt = Column(String(30), nullable=True)
    sucessaoVinc_dtAdm = Column(String(10), nullable=True)
    sucessaoVinc_dtTransf = Column(String(10), nullable=True)   # XSD: data de transferência (obrigatório)
    # infoTerm (encerramento TSVE)
    infoTerm_dtTerm = Column(String(10), nullable=True)
    infoTerm_mtvDesligTSV = Column(String(2), nullable=True)

    # Relacionamentos
    trabalhador = relationship("S2500IdeTrab", back_populates="contratos")
    ide_estab = relationship("S2500IdeEstab", back_populates="contrato", uselist=False, cascade="all, delete-orphan")
    periodos = relationship("S2500IdePeriodo", back_populates="contrato", cascade="all, delete-orphan")
    remuneracoes = relationship("S2500Remuneracao", back_populates="contrato", cascade="all, delete-orphan")
    observacoes = relationship("S2500Observacao", back_populates="contrato", cascade="all, delete-orphan")
    mud_categ_ativ = relationship("S2500MudCategAtiv", back_populates="contrato", cascade="all, delete-orphan")
    unic_contr = relationship("S2500UnicContr", back_populates="contrato", cascade="all, delete-orphan")


class S2500Remuneracao(database.Base):
    """S-2500 > infoContr > infoCompl > remuneracao (0-99)
    Informações de remuneração e periodicidade de pagamento.
    OBRIGATÓRIO quando tpContr≠6 E tpRegTrab=1 (CLT) OU codCateg in [721,722,771].
    """
    __tablename__ = "s2500_remuneracao"

    id = Column(Integer, primary_key=True, autoincrement=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False, index=True)
    dtRemun = Column(String(10), nullable=False)        # YYYY-MM-DD - Data de vigência
    vrSalFx = Column(String(20), nullable=False)        # Decimal - Salário fixo (0 se undSalFixo=7)
    undSalFixo = Column(String(1), nullable=False)      # 1-7 - Unidade de salário
    dscSalVar = Column(String(999), nullable=True)      # Descrição salário variável (obrig. se undSalFixo=6 ou 7)

    contrato = relationship("S2500InfoContr", back_populates="remuneracoes")


class S2500IdeEstab(database.Base):
    """S-2500 > ideEstab + infoVlr - Estabelecimento e valores"""
    __tablename__ = "s2500_ide_estab"

    id = Column(Integer, primary_key=True, autoincrement=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False)
    tpInsc = Column(String(1))          # 1=CNPJ, 2=CPF
    nrInsc = Column(String(14))         # CNPJ/CPF do estabelecimento
    # infoVlr
    compIni = Column(String(7))         # Competência inicial (YYYY-MM)
    compFim = Column(String(7))         # Competência final (YYYY-MM)
    indReperc = Column(String(1))       # 1=Decisão com repercussão tributária/FGTS
    indenSD = Column(String(1))         # S/N - indenização substitutiva seguro desemprego
    indenAbono = Column(String(1))      # S/N - indenização substitutiva abono salarial
    contrato = relationship("S2500InfoContr", back_populates="ide_estab")
    abonos = relationship("S2500Abono", back_populates="ide_estab", cascade="all, delete-orphan")


class S2500IdePeriodo(database.Base):
    """S-2500 > idePeriodo - Períodos com bases de cálculo, FGTS, etc."""
    __tablename__ = "s2500_ide_periodo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id", ondelete="CASCADE"), nullable=False, index=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False)
    perRef = Column(String(7), nullable=False)   # YYYY-MM
    # baseCalculo
    vrBcCpMensal = Column(Float, nullable=True)          # BC CP Mensal (DECIMAL)
    vrInss = Column(Float, nullable=True)                # INSS Salário (DECIMAL)
    vrBcCp13 = Column(Float, nullable=True)              # BC CP 13º (DECIMAL)
    vrInss13 = Column(Float, nullable=True)              # INSS 13º (DECIMAL)
    infoAgNocivo = Column(String(1), nullable=True)      # Agente nocivo
    # infoFGTS
    vrBcFGTSProcTrab = Column(Float, nullable=True)      # BC FGTS proc trab (DECIMAL)
    vrBcFGTSSefip = Column(Float, nullable=True)         # BC FGTS SEFIP (DECIMAL)
    vrBcFGTSDecAnt = Column(Float, nullable=True)        # BC FGTS dec anterior (DECIMAL)
    # baseMudCateg (se mudou categoria)
    vrBcCPrev = Column(Float, nullable=True)             # (DECIMAL)
    baseMudCateg_codCateg = Column(String(3), nullable=True)  # XSD: código categoria na mudança

    contrato = relationship("S2500InfoContr", back_populates="periodos")
    info_interm = relationship("S2500InfoInterm", back_populates="periodo", cascade="all, delete-orphan")


class S2500Observacao(database.Base):
    """S-2500 > infoContr > observacoes - Observações do contrato (0-99)"""
    __tablename__ = "s2500_observacoes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False, index=True)
    observacao = Column(Text, nullable=False)

    contrato = relationship("S2500InfoContr", back_populates="observacoes")


class S2500MudCategAtiv(database.Base):
    """S-2500 > infoContr > mudCategAtiv - Mudança de categoria/atividade (0-99)"""
    __tablename__ = "s2500_mud_categ_ativ"

    id = Column(Integer, primary_key=True, autoincrement=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False, index=True)
    codCateg = Column(String(3), nullable=False)
    natAtividade = Column(String(1), nullable=True)
    dtMudCategAtiv = Column(String(10), nullable=False)

    contrato = relationship("S2500InfoContr", back_populates="mud_categ_ativ")


class S2500UnicContr(database.Base):
    """S-2500 > infoContr > unicContr - Contrato único (0-99)"""
    __tablename__ = "s2500_unic_contr"

    id = Column(Integer, primary_key=True, autoincrement=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"), nullable=False, index=True)
    matUnic = Column(String(30), nullable=False)
    codCateg = Column(String(3), nullable=False)
    dtInicio = Column(String(10), nullable=False)

    contrato = relationship("S2500InfoContr", back_populates="unic_contr")


class S2500Abono(database.Base):
    """S-2500 > ideEstab > abono - Anos-base de abono (0-99)"""
    __tablename__ = "s2500_abonos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ide_estab_id = Column(Integer, ForeignKey("s2500_ide_estab.id", ondelete="CASCADE"), nullable=False, index=True)
    anoBase = Column(String(4), nullable=False)

    ide_estab = relationship("S2500IdeEstab", back_populates="abonos")


class S2500InfoInterm(database.Base):
    """S-2500 > idePeriodo > infoInterm - Dias trabalhados intermitente (0-31)"""
    __tablename__ = "s2500_info_interm"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ide_periodo_id = Column(Integer, ForeignKey("s2500_ide_periodo.id", ondelete="CASCADE"), nullable=False, index=True)
    dia = Column(Integer, nullable=False)
    hrsTrab = Column(String(10), nullable=True)

    periodo = relationship("S2500IdePeriodo", back_populates="info_interm")
