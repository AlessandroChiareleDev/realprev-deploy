from pydantic import BaseModel, ConfigDict, Field, model_serializer, computed_field
from typing import Optional, List, Any, Union
from datetime import date
try:
    from .models import RoleEnum
except ImportError:
    from models import RoleEnum

# This config allows Pydantic to create models from ORM objects
orm_config = ConfigDict(from_attributes=True, populate_by_name=True)

# --- Schemas for data coming FROM the frontend (Create Schemas) ---
# These match the structure of the React form state, where most things are strings

class IdeEmpregadorCreate(BaseModel):
    tplnsc: str
    nrinsc: str
    codCNAE: str
    natJur: str
    fae_id: Optional[str] = None

class EvtContProcCreate(BaseModel):
    tpProc: str
    nrProcTrab: str
    perApurPgto: str
    ideSeqProc: str
    obs: str
    perprocini: str
    perprocfim: str

class IdeTrabCreate(BaseModel):
    cpfTrab: str
    observacao: str
    has_installment: Optional[bool] = False
    installment_type: Optional[str] = None
    num_installments: Optional[int] = None
    manual_entry_mode: Optional[str] = None

class InfoCRContribCreate(BaseModel):
    tpCR: str
    vrCR: str
    descrRec: str

class CalcTribCreate(BaseModel):
    perRef: str
    vrBcCpMensal: str
    vrinss: str
    vrBcCp13: str
    vrinss13: str
    infoCRContrib: List[InfoCRContribCreate]

class RendIsen0561Create(BaseModel):
    vlrDiarias: str
    vlrAjudaCusto: str
    vlrindResContrato: str
    vlrAbonoPec: str
    vlrAuxMoradia: str

class DespProcJudCreate(BaseModel):
    vlrDespCustas: str
    vlrDespAdvogados: str

class IdeAdvCreate(BaseModel):
    tplnsc: str
    nrlnsc: str
    vlrAdv: str

class BenefPenCreate(BaseModel):
    cpfDep: str
    vlrDepenSusp: str

class DedSuspCreate(BaseModel):
    indTpDeducao: str
    vlrDedSusp: str
    benefPen: List[BenefPenCreate] = []

class InfoValoresCreate(BaseModel):
    indApuracao: str
    vlrNRetido: str
    vlrDepJud: str
    vlrCmpAnoCal: str
    vlrCmpAnoAnt: str
    vlrRendSusp: str
    dedSusp: List[DedSuspCreate] = []

class InfoProcRetCreate(BaseModel):
    tpProcRet: str
    nrProcRet: str
    codSusp: Optional[str] = None
    infoValores: Optional[InfoValoresCreate] = None

class DedDepenCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrDeducao: str

class PenAlimCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrPensao: str

class InfoIRCreate(BaseModel):
    vrRendTrib: str
    vrRendTrib13: str
    vrRendMoleGrave: str
    vrRendMoleGrave13: str
    vrRendIsen65: str
    vrRendIsen65Dec: str
    vrPrevOficial: str
    vrPrevOficial13: str
    vrJurosMora: str
    vrJurosMora13: str
    vlrRendIsenNTrib: str
    descRedimentolsenNTrib: str
    rendIsen0561: Optional[RendIsen0561Create] = None

class InfoRRACreate(BaseModel):
    descRRA: str
    qtdMesesRRA: str
    despProcJud: Optional[DespProcJudCreate] = None
    ideAdv: List[IdeAdvCreate] = []

class InfoCRIRRFCreate(BaseModel):
    tpCR: str
    vrCR: str
    vrCR13: str
    infoIR: Optional[InfoIRCreate] = None
    infoRRA: Optional[InfoRRACreate] = None
    dedDepen: Optional[DedDepenCreate] = None
    penAlim: Optional[PenAlimCreate] = None
    infoProcRet: Optional[InfoProcRetCreate] = None

class InfoDepCreate(BaseModel):
    cpfDep: str
    dtNascto: str
    nome: str
    depIRRF: str
    tpDep: Optional[int] = None
    descrDep: str

class InfoIRComplemCreate(BaseModel):
    dtLaudo: str
    infoDep: List[InfoDepCreate]

class S2501Create(BaseModel):
    ideEmpregador: IdeEmpregadorCreate
    evtContProc: EvtContProcCreate
    ideTrab: IdeTrabCreate
    calculoTributos: List[CalcTribCreate]
    infoCRIRRF: Optional[InfoCRIRRFCreate] = None
    infoIRComplem: Optional[InfoIRComplemCreate] = None
    # Accept either a mapping of year->value or a list of { ano, percentual } objects from the frontend
    gilrat_adjustments: Optional[Union[dict, List[dict], Any]] = None
    result_calcs: Optional[List['ResultCalc']] = None
    parcelamentos: Optional[List['Parcelamento']] = None


class CalculationParameters(BaseModel):
    has_installment: bool
    installment_type: Optional[str] = None
    num_installments: Optional[int] = None
    per_apur_pgto: Optional[str] = None

class CalculationPreviewRequest(BaseModel):
    form_data: S2501Create
    calc_params: CalculationParameters

# --- Schemas for data going TO the frontend (Read Schemas) ---
# These match the database model types (float, int, etc.)

class TabCRPrev(BaseModel):
    model_config = orm_config
    id: int
    tpCRcod: str
    descricaoCR: str

class Fae(BaseModel):
    model_config = orm_config
    id: str
    aliquota: float
    descricao: str

class TipoDepen(BaseModel):
    model_config = orm_config
    id: str
    codigo: str
    descricao: str

class IdeEmpregador(BaseModel):
    model_config = orm_config
    id: int
    tplnsc: Optional[int] = None
    nrinsc: Optional[str] = None
    codCNAE: Optional[str] = None
    natJur: Optional[str] = None
    fae_id: Optional[str] = None

class IdeProc(BaseModel):
    model_config = orm_config
    id: int
    nrProc: Optional[str] = None
    tpProc: Optional[int] = None

class IdeEvento(BaseModel):
    model_config = orm_config
    id: int
    indRetif: Optional[int] = None
    nrRecibo: Optional[str] = None
    tpAmb: Optional[int] = None
    procEmi: Optional[int] = None
    verProc: Optional[str] = None

class EvtContProc(BaseModel):
    model_config = orm_config
    id: int
    tpProc: Optional[int] = None
    nrProcTrab: Optional[str] = None
    perApurPgto: Optional[str] = None
    ideSeqProc: Optional[str] = None
    obs: Optional[str] = None
    perprocini: Optional[str] = None
    perprocfim: Optional[str] = None
    ideEmpregador: Optional[IdeEmpregador] = None
    ideProc: Optional[IdeProc] = None
    ideEvento: Optional[IdeEvento] = None

class IdeEventoUpdate(BaseModel):
    indRetif: int

class InfoCRContrib(BaseModel):
    model_config = orm_config
    id: int
    tpCR: Optional[int] = None
    vrCR: Optional[float] = None
    descrRec: Optional[str] = None

class CalcTrib(BaseModel):
    model_config = orm_config
    id: int
    perRef: Optional[str] = None
    vrBcCpMensal: Optional[float] = None
    vrBcCp13: Optional[float] = None
    vrinss: Optional[float] = None
    vrinss13: Optional[float] = None
    infoCRContrib: List[InfoCRContrib] = []

class RendIsen0561(BaseModel):
    model_config = orm_config
    id: int
    vlrDiarias: Optional[float] = None
    vlrAjudaCusto: Optional[float] = None
    vlrindResContrato: Optional[float] = None
    vlrAbonoPec: Optional[float] = None
    vlrAuxMoradia: Optional[float] = None

class InfoIR(BaseModel):
    model_config = orm_config
    id: int
    vrRendTrib: Optional[float] = None
    vrRendTrib13: Optional[float] = None
    vrRendMoleGrave: Optional[float] = None
    vrRendMoleGrave13: Optional[float] = None
    vrRendIsen65: Optional[float] = None
    vrRendIsen65Dec: Optional[float] = None
    vrPrevOficial: Optional[float] = None
    vrPrevOficial13: Optional[float] = None
    vrJurosMora: Optional[float] = None
    vrJurosMora13: Optional[float] = None
    vlrRendIsenNTrib: Optional[float] = None
    descRedimentolsenNTrib: Optional[str] = None
    rendIsen0561: Optional[RendIsen0561] = None

class DespProcJud(BaseModel):
    model_config = orm_config
    id: int
    vlrDespCustas: Optional[float] = None
    vlrDespAdvogados: Optional[float] = None

class IdeAdv(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    id: int
    tplnsc: Optional[int] = None
    nrlnsc: Optional[str] = None
    vlrAdv: Optional[float] = None

class InfoRRA(BaseModel):
    model_config = orm_config
    id: int
    descRRA: Optional[str] = None
    qtdMesesRRA: Optional[int] = None
    despProcJud: Optional[DespProcJud] = None
    ideAdv: List[IdeAdv] = []

class DedDepen(BaseModel):
    model_config = orm_config
    id: int
    tpRend: Optional[int] = None
    cpfDep: Optional[str] = None
    vlrDeducao: Optional[float] = None

class PenAlim(BaseModel):
    model_config = orm_config
    id: int
    tpRend: Optional[int] = None
    cpfDep: Optional[str] = None
    vlrPensao: Optional[float] = None

class BenefPen(BaseModel):
    model_config = orm_config
    id: int
    cpfDep: Optional[str] = None
    vlrDepenSusp: Optional[float] = None

class DedSusp(BaseModel):
    model_config = orm_config
    id: int
    indTpDeducao: Optional[int] = None
    vlrDedSusp: Optional[float] = None
    benefPen: List[BenefPen] = []

class InfoValores(BaseModel):
    model_config = orm_config
    id: int
    indApuracao: Optional[int] = None
    vlrNRetido: Optional[float] = None
    vlrDepJud: Optional[float] = None
    vlrCmpAnoCal: Optional[float] = None
    vlrCmpAnoAnt: Optional[float] = None
    vlrRendSusp: Optional[float] = None
    dedSusp: List[DedSusp] = []

class InfoProcRet(BaseModel):
    model_config = orm_config
    id: int
    tpProcRet: Optional[int] = None
    nrProcRet: Optional[str] = None
    codSusp: Optional[str] = None
    infoValores: Optional[InfoValores] = None

class InfoCRIRRF(BaseModel):
    model_config = orm_config
    id: int
    tpCR: Optional[int] = None
    vrCR: Optional[float] = None
    vrCR13: Optional[float] = None
    infoIR: Optional[InfoIR] = None
    infoRRA: Optional[InfoRRA] = None
    dedDepen: Optional[DedDepen] = None
    penAlim: Optional[PenAlim] = None
    infoProcRet: Optional[InfoProcRet] = None

class InfoDep(BaseModel):
    model_config = orm_config
    id: int
    cpfDep: Optional[str] = None
    dtNascto: Optional[date] = None
    nome: Optional[str] = None
    depIRRF: Optional[str] = None
    tpDep: Optional[str] = None # Changed from str to int
    descrDep: Optional[str] = None
    tipoDepen: Optional[TipoDepen] = None # Added relationship

class InfoIRComplem(BaseModel):
    model_config = orm_config
    id: int
    dtLaudo: Optional[date] = None
    infoDep: List[InfoDep] = []
    
class ParcelamentoBase(BaseModel):
    parcela: int
    mesano_pagto: date
    cpf: str
    proceso: str
    periodo: date
    basecal: float
    basecaldec: float
    insscal: float
    inssdec: float
    insstotal: float
    codreceitainss: Optional[str] = None
    gilrat: float
    codreceitagilrat: Optional[str] = None
    contribpatronal: float
    contribpatrondecreceita: Optional[str] = None
    saleduc: float
    saleducreceita: Optional[str] = None
    incra: float
    incrareceita: Optional[str] = None
    senai: float
    senaireceita: Optional[str] = None
    sesi: float
    sesireceita: Optional[str] = None
    sebrae: float
    sebraireceita: Optional[str] = None
    senac: float
    senacreceita: Optional[str] = None
    sesc: float
    sescreceita: Optional[str] = None
    dpc: float
    dpcreceita: Optional[str] = None
    fundaerov: float
    fundaerocreceita: Optional[str] = None
    sest: float
    sestreceita: Optional[str] = None
    senat: float
    senatreceita: Optional[str] = None
    senar: float
    senarreceita: Optional[str] = None
    sescoop: float
    sescoopreceita: Optional[str] = None

class ParcelamentoCreate(ParcelamentoBase):
    pass

class Parcelamento(ParcelamentoBase):
    model_config = orm_config

class IdeTrab(BaseModel):
    model_config = orm_config
    id: int
    cpfTrab: str
    observacao: Optional[str] = None
    has_installment: Optional[bool] = False
    installment_type: Optional[str] = None
    num_installments: Optional[int] = None
    manual_entry_mode: Optional[str] = None
    evtContProc: Optional[EvtContProc] = None
    calcTribs: List[CalcTrib] = []
    infoCRIRRFs: List[InfoCRIRRF] = []
    infoIRComplem: Optional[InfoIRComplem] = None
    ajuste_gilrat: List['AjusteGilrat'] = []
    result_calcs: List['ResultCalc'] = []
    parcelamentos: List[Parcelamento] = [] # New field for installment data

class ResultCalc(BaseModel):
    model_config = orm_config
    cpf: str
    proceso: str
    periodo: date
    basecal: Optional[float] = None
    basecaldec: Optional[float] = None
    insscal: Optional[float] = None
    inssdec: Optional[float] = None
    insstotal: Optional[float] = None
    codreceitainss: Optional[str] = None
    gilrat: Optional[float] = None
    codreceitagilrat: Optional[str] = None
    contribpatronal: Optional[float] = None
    contribpatrondecreceita: Optional[str] = None
    saleduc: Optional[float] = None
    saleducreceita: Optional[str] = None
    incra: Optional[float] = None
    incrareceita: Optional[str] = None
    senai: Optional[float] = None
    senaireceita: Optional[str] = None
    sesi: Optional[float] = None
    sesireceita: Optional[str] = None
    sebrae: Optional[float] = None
    sebraireceita: Optional[str] = None
    senac: Optional[float] = None
    senacreceita: Optional[str] = None
    sesc: Optional[float] = None
    sescreceita: Optional[str] = None
    dpc: Optional[float] = None
    dpcreceita: Optional[str] = None
    fundaerov: Optional[float] = None
    fundaerocreceita: Optional[str] = None
    sest: Optional[float] = None
    sestreceita: Optional[str] = None
    senat: Optional[float] = None
    senatreceita: Optional[str] = None
    senar: Optional[float] = None
    senarreceita: Optional[str] = None
    sescoop: Optional[float] = None
    sescoopreceita: Optional[str] = None


class AjusteGilrat(BaseModel):
    model_config = orm_config
    ano: int
    percentual: float
    cpffuncionario: str

class CalculationPreviewResult(BaseModel):
    result_calcs: List[ResultCalc]
    parcelamentos: List[Parcelamento]

# --- Schemas for other models ---

class UserBase(BaseModel):
    username: str
    role: RoleEnum
    disabled: Optional[bool] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[RoleEnum] = None
    password: Optional[str] = None

class User(UserBase):
    model_config = orm_config
    id: int


class Token(BaseModel):
    access_token: str
    token_type: str
    force_password_change: bool = False

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[RoleEnum] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

# --- Repositório WebService Schemas ---

class ReposWebServiceCreate(BaseModel):
    cnpjEmpr: Optional[str] = None
    cpfTrab: str
    processo: str
    tipo: str  # E, R, D
    nrorecibo: Optional[str] = None
    dtenvio: Optional[str] = None
    dtrecep: Optional[str] = None
    status: Optional[str] = None  # S, R
    ocorr: Optional[str] = None

class ReposWebService(BaseModel):
    model_config = orm_config
    id: int
    cnpjEmpr: Optional[str] = None
    cpfTrab: str
    processo: str
    tipo: str
    nrorecibo: Optional[str] = None
    dtenvio: Optional[str] = None
    dtrecep: Optional[str] = None
    status: Optional[str] = None
    ocorr: Optional[str] = None


# =============================================================================
# SCHEMAS EMPRESA (Company) - FASE 3
# =============================================================================

class CompanyBase(BaseModel):
    """Campos comuns de Company"""
    cnpj: str = Field(..., min_length=14, max_length=14, description="CNPJ 14 dígitos sem formatação")
    razao_social: str = Field(..., max_length=200)
    nome_fantasia: Optional[str] = Field(None, max_length=200)
    cod_cnae: Optional[str] = Field(None, max_length=7, description="Código CNAE 7 dígitos")
    nat_jur: Optional[str] = Field(None, max_length=4, description="Natureza Jurídica 4 dígitos")
    tp_insc: Optional[int] = Field(1, description="Tipo de inscrição: 1-CNPJ, 2-CPF")
    ind_coop: Optional[str] = Field('N', max_length=1, description="Indicador de cooperativa: S/N")
    ind_constr: Optional[str] = Field('N', max_length=1, description="Indicador de construtora: S/N")
    classificacao_tributaria: Optional[str] = Field(None, max_length=2)
    logradouro: Optional[str] = Field(None, max_length=200)
    numero: Optional[str] = Field(None, max_length=20)
    complemento: Optional[str] = Field(None, max_length=100)
    bairro: Optional[str] = Field(None, max_length=100)
    municipio: Optional[str] = Field(None, max_length=100)
    uf: Optional[str] = Field(None, max_length=2)
    cep: Optional[str] = Field(None, max_length=8)
    telefone: Optional[str] = Field(None, max_length=15)
    email: Optional[str] = Field(None, max_length=150)


class CompanyCreate(CompanyBase):
    """Criação de Company"""
    pass


class CompanyUpdate(BaseModel):
    """Atualização parcial de Company"""
    razao_social: Optional[str] = Field(None, max_length=200)
    nome_fantasia: Optional[str] = Field(None, max_length=200)
    cod_cnae: Optional[str] = Field(None, max_length=7)
    nat_jur: Optional[str] = Field(None, max_length=4)
    tp_insc: Optional[int] = None
    ind_coop: Optional[str] = None
    ind_constr: Optional[str] = None
    classificacao_tributaria: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    cep: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    serpro_data: Optional[bool] = None


class Company(CompanyBase):
    """Response Company completo"""
    model_config = orm_config
    id: int
    ativa: bool = True
    serpro_data: bool = False
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None


class CompanyList(BaseModel):
    """Lista paginada de Companies"""
    items: List[Company]
    total: int
    page: int
    per_page: int


# =============================================================================
# SCHEMAS FUNCIONÁRIO (Employee) - FASE 3
# =============================================================================

class EmployeeBase(BaseModel):
    """Campos comuns de Employee"""
    cpf: str = Field(..., min_length=11, max_length=11, description="CPF 11 dígitos sem formatação")
    nome: str = Field(..., max_length=200)
    company_id: int = Field(..., description="ID da empresa vinculada")
    matricula: Optional[str] = Field(None, max_length=30)
    data_nascimento: Optional[str] = Field(None, description="Data YYYY-MM-DD")
    data_admissao: Optional[str] = Field(None, description="Data YYYY-MM-DD")
    cbo: Optional[str] = Field(None, max_length=6)
    cargo: Optional[str] = Field(None, max_length=100)
    salario: Optional[float] = None
    tipo_contrato: Optional[int] = None
    grau_instrucao: Optional[str] = Field(None, max_length=2)
    sexo: Optional[str] = Field(None, max_length=1)
    estado_civil: Optional[int] = None
    raca_cor: Optional[int] = None
    nis_pis_pasep: Optional[str] = Field(None, max_length=11)
    ctps: Optional[str] = Field(None, max_length=20)
    ctps_serie: Optional[str] = Field(None, max_length=10)
    rg: Optional[str] = Field(None, max_length=20)
    cep: Optional[str] = Field(None, max_length=8)
    logradouro: Optional[str] = Field(None, max_length=255)
    numero: Optional[str] = Field(None, max_length=10)
    bairro: Optional[str] = Field(None, max_length=100)
    municipio: Optional[str] = Field(None, max_length=100)
    uf: Optional[str] = Field(None, max_length=2)
    telefone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=255)


class EmployeeCreate(EmployeeBase):
    """Criação de Employee"""
    pass


class EmployeeUpdate(BaseModel):
    """Atualização parcial de Employee"""
    nome: Optional[str] = Field(None, max_length=200)
    company_id: Optional[int] = None
    matricula: Optional[str] = None
    data_nascimento: Optional[str] = None
    data_admissao: Optional[str] = None
    cbo: Optional[str] = None
    cargo: Optional[str] = None
    salario: Optional[float] = None
    tipo_contrato: Optional[int] = None
    grau_instrucao: Optional[str] = None
    sexo: Optional[str] = None
    estado_civil: Optional[int] = None
    raca_cor: Optional[int] = None
    nis_pis_pasep: Optional[str] = None
    ctps: Optional[str] = None
    ctps_serie: Optional[str] = None
    rg: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    serpro_data: Optional[bool] = None
    ativo: Optional[bool] = None


class Employee(EmployeeBase):
    """Response Employee completo"""
    model_config = orm_config
    id: int
    ativo: bool = True
    serpro_data: bool = False
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None


class EmployeeWithCompany(Employee):
    """Employee com dados da empresa aninhados"""
    company: Optional[Company] = None


class EmployeeList(BaseModel):
    """Lista paginada de Employees"""
    items: List[Employee]
    total: int
    page: int
    per_page: int


# =============================================================================
# SCHEMAS SERPRO - FASE 3
# =============================================================================

class SerproCNPJResponse(BaseModel):
    """Resposta consulta CNPJ SERPRO"""
    cnpj: str
    razao_social: Optional[str] = None
    nome_fantasia: Optional[str] = None
    situacao_cadastral: Optional[str] = None
    data_situacao: Optional[str] = None
    natureza_juridica: Optional[str] = None
    cnae_principal: Optional[str] = None
    endereco: Optional[dict] = None
    raw_data: Optional[dict] = None
    from_cache: bool = False


class SerpoCPFResponse(BaseModel):
    """Resposta consulta CPF SERPRO"""
    cpf: str
    nome: Optional[str] = None
    situacao_cadastral: Optional[str] = None
    data_nascimento: Optional[str] = None
    raw_data: Optional[dict] = None
    from_cache: bool = False
