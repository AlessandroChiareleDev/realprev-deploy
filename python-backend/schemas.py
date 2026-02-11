from pydantic import BaseModel, ConfigDict, Field, model_serializer, computed_field, field_serializer, field_validator, model_validator
from typing import Optional, List, Any, Union
from datetime import date, datetime
from models import RoleEnum
import validators as doc_validators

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
    coop: Optional[str] = 'N'
    ccp: Optional[str] = 'N'
    agro: Optional[str] = 'N'
    setor: Optional[str] = 'industria'  # 'industria' = FPAS 507, 'comercio' = FPAS 515
    # Campos Simples Nacional / MEI (vindos da consulta SERPRO)
    optante_simples: Optional[bool] = None
    optante_mei: Optional[bool] = None
    
    @field_validator('tplnsc')
    @classmethod
    def validate_tplnsc_required(cls, v):
        """Valida que tplnsc é obrigatório (O)"""
        if not v or v.strip() == '':
            raise ValueError("Tipo de Inscrição (tplnsc) é obrigatório")
        return v
    
    @field_validator('nrinsc')
    @classmethod
    def validate_nrinsc(cls, v, info):
        """Valida que nrinsc é obrigatório (O) e formato válido"""
        # Validação de obrigatoriedade
        cleaned = ''.join(filter(str.isdigit, v or ''))
        if not cleaned:
            raise ValueError("Número de Inscrição (nrinsc) é obrigatório")
        
        # Validação de formato
        if v and 'tplnsc' in info.data:
            if info.data['tplnsc'] == '1':  # CNPJ
                is_valid, error_msg = doc_validators.validate_cnpj(v)
                if not is_valid:
                    raise ValueError(f"CNPJ inválido: {error_msg}")
            elif info.data['tplnsc'] == '2':  # CPF
                is_valid, error_msg = doc_validators.validate_cpf(v)
                if not is_valid:
                    raise ValueError(f"CPF inválido: {error_msg}")
        return v

class EvtContProcCreate(BaseModel):
    tpProc: str
    nrProcTrab: str
    perApurPgto: str
    ideSeqProc: str
    obs: str
    perprocini: str
    perprocfim: str
    
    @field_validator('nrProcTrab')
    @classmethod
    def validate_nrproc_required(cls, v):
        """Valida que nrProcTrab é obrigatório (O) - ide_procs.nrproc"""
        cleaned = ''.join(filter(str.isdigit, v or ''))
        if not cleaned:
            raise ValueError("Número do Processo (nrProcTrab) é obrigatório")
        return v
    
    @field_validator('perApurPgto')
    @classmethod
    def validate_perapurpgto_required(cls, v):
        """Valida que perApurPgto é obrigatório (O)"""
        if not v or v.strip() == '':
            raise ValueError("Período de Apuração/Pagamento (perApurPgto) é obrigatório")
        return v
    
    @field_validator('ideSeqProc')
    @classmethod
    def validate_ideseqproc_required(cls, v):
        """Valida que ideSeqProc é obrigatório (O)"""
        if not v or v.strip() == '':
            raise ValueError("Sequencial do Processo (ideSeqProc) é obrigatório")
        return v
    
    @model_validator(mode='after')
    def validate_perprocini_perprocfim(self):
        """Valida que perprocini e perprocfim são OC (se um preenchido, o outro deve estar)"""
        perprocini = self.perprocini or ''
        perprocfim = self.perprocfim or ''
        
        perprocini_filled = perprocini.strip() != ''
        perprocfim_filled = perprocfim.strip() != ''
        
        if perprocini_filled and not perprocfim_filled:
            raise ValueError("Período Final do Processo (perprocfim) é obrigatório quando Período Inicial está preenchido")
        if perprocfim_filled and not perprocini_filled:
            raise ValueError("Período Inicial do Processo (perprocini) é obrigatório quando Período Final está preenchido")
        
        return self

class IdeTrabCreate(BaseModel):
    cpfTrab: str
    observacao: str
    has_installment: Optional[bool] = False
    installment_type: Optional[str] = None
    num_installments: Optional[int] = None
    manual_entry_mode: Optional[str] = None
    
    @field_validator('cpfTrab')
    @classmethod
    def validate_cpf_trab(cls, v):
        """Valida que cpfTrab é obrigatório (O) e formato válido"""
        # Validação de obrigatoriedade
        cleaned = ''.join(filter(str.isdigit, v or ''))
        if not cleaned:
            raise ValueError("CPF do Trabalhador (cpfTrab) é obrigatório")
        
        # Validação de formato
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

class InfoCRContribCreate(BaseModel):
    tpCR: str
    vrCR: str
    descrRec: str
    
    @model_validator(mode='after')
    def validate_tpcr_required_when_vrcr_filled(self):
        """Valida que tpCR é obrigatório (O) quando vrCR está preenchido - info_cr_contribs.tpCR"""
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        if is_currency_filled(self.vrCR):
            if not self.tpCR or self.tpCR.strip() == '':
                raise ValueError("Código de Receita (tpCR) é obrigatório quando Valor está preenchido")
        
        return self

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
    
    @field_validator('nrlnsc')
    @classmethod
    def validate_nrlnsc(cls, v, info):
        if v and 'tplnsc' in info.data:
            if info.data['tplnsc'] == '1':  # CNPJ
                is_valid, error_msg = doc_validators.validate_cnpj(v)
                if not is_valid:
                    raise ValueError(f"CNPJ inválido: {error_msg}")
            elif info.data['tplnsc'] == '2':  # CPF
                is_valid, error_msg = doc_validators.validate_cpf(v)
                if not is_valid:
                    raise ValueError(f"CPF inválido: {error_msg}")
        return v

class BenefPenCreate(BaseModel):
    cpfDep: str
    vlrDepenSusp: str
    
    @field_validator('cpfDep')
    @classmethod
    def validate_cpf_dep(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

class DedSuspCreate(BaseModel):
    indTpDeducao: str
    vlrDedSusp: str
    benefPen: List[BenefPenCreate] = []
    
    @model_validator(mode='after')
    def validate_indtpdeducao_required_when_value_filled(self):
        """Valida que indTpDeducao é obrigatório (OC) quando vlrDedSusp está preenchido - ded_susps"""
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        if is_currency_filled(self.vlrDedSusp):
            if not self.indTpDeducao or self.indTpDeducao.strip() == '':
                raise ValueError("Tipo de Dedução (indTpDeducao) é obrigatório quando Valor está preenchido")
        
        return self

class InfoValoresCreate(BaseModel):
    indApuracao: str
    vlrNRetido: str
    vlrDepJud: str
    vlrCmpAnoCal: str
    vlrCmpAnoAnt: str
    vlrRendSusp: str
    dedSusp: List[DedSuspCreate] = []
    
    @model_validator(mode='after')
    def validate_indapuracao_required_when_values_filled(self):
        """Valida que indApuracao é obrigatório (OC) quando valores estão preenchidos - info_valores"""
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        any_value_filled = (
            is_currency_filled(self.vlrNRetido) or
            is_currency_filled(self.vlrDepJud) or
            is_currency_filled(self.vlrCmpAnoCal) or
            is_currency_filled(self.vlrCmpAnoAnt) or
            is_currency_filled(self.vlrRendSusp)
        )
        
        if any_value_filled:
            if not self.indApuracao or self.indApuracao.strip() == '':
                raise ValueError("Indicativo de Apuração (indApuracao) é obrigatório quando valores estão preenchidos")
        
        return self

class InfoProcRetCreate(BaseModel):
    tpProcRet: str
    nrProcRet: str
    codSusp: Optional[str] = None
    infoValores: Optional[InfoValoresCreate] = None
    
    @model_validator(mode='after')
    def validate_tpprocret_required_when_nrprocret_filled(self):
        """Valida que tpProcRet é obrigatório (OC) quando nrProcRet está preenchido - info_proc_rets"""
        nrprocret_cleaned = ''.join(filter(str.isdigit, self.nrProcRet or ''))
        
        if nrprocret_cleaned:
            if not self.tpProcRet or self.tpProcRet.strip() == '':
                raise ValueError("Tipo de Processo (tpProcRet) é obrigatório quando Número do Processo está preenchido")
        
        return self

class DedDepenCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrDeducao: str
    
    @field_validator('cpfDep')
    @classmethod
    def validate_cpf_dep(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v
    
    @model_validator(mode='after')
    def validate_tprend_vlrdeducao_required_when_cpfdep_filled(self):
        """Valida que tpRend e vlrDeducao são obrigatórios (OC) quando cpfDep está preenchido - ded_depens"""
        cpfdep_cleaned = ''.join(filter(str.isdigit, self.cpfDep or ''))
        
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        if cpfdep_cleaned:
            if not self.tpRend or self.tpRend.strip() == '':
                raise ValueError("Tipo de Rendimento (tpRend) é obrigatório quando CPF do Dependente está preenchido")
            if not is_currency_filled(self.vlrDeducao):
                raise ValueError("Valor da Dedução (vlrDeducao) é obrigatório quando CPF do Dependente está preenchido")
        
        return self

class PenAlimCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrPensao: str
    
    @field_validator('cpfDep')
    @classmethod
    def validate_cpf_dep(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v
    
    @model_validator(mode='after')
    def validate_tprend_vlrpensao_required_when_cpfdep_filled(self):
        """Valida que tpRend e vlrPensao são obrigatórios (OC) quando cpfDep está preenchido - pen_alims"""
        cpfdep_cleaned = ''.join(filter(str.isdigit, self.cpfDep or ''))
        
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        if cpfdep_cleaned:
            if not self.tpRend or self.tpRend.strip() == '':
                raise ValueError("Tipo de Rendimento (tpRend) é obrigatório quando CPF do Dependente está preenchido")
            if not is_currency_filled(self.vlrPensao):
                raise ValueError("Valor da Pensão (vlrPensao) é obrigatório e deve ser maior que zero quando CPF do Dependente está preenchido")
        
        return self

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
    
    @model_validator(mode='after')
    def validate_tpcr_required_when_values_filled(self):
        """Valida que tpCR é obrigatório (OC) quando vrCR ou vrCR13 estão preenchidos - info_crirfs"""
        def is_currency_filled(val):
            if not val or val == '':
                return False
            cleaned = ''.join(filter(str.isdigit, val or ''))
            return len(cleaned) > 0 and int(cleaned) > 0
        
        if is_currency_filled(self.vrCR) or is_currency_filled(self.vrCR13):
            if not self.tpCR or self.tpCR.strip() == '':
                raise ValueError("Código de Receita IRRF (tpCR) é obrigatório quando valores de IRRF estão preenchidos")
        
        return self

class InfoDepCreate(BaseModel):
    cpfDep: str
    dtNascto: str
    nome: str
    depIRRF: str
    tpDep: Optional[int] = None
    descrDep: str
    
    @field_validator('cpfDep')
    @classmethod
    def validate_cpf_dep(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v
    
    @model_validator(mode='after')
    def validate_fields_required_when_nome_filled(self):
        """Valida que cpfDep, dtNascto e depIRRF são obrigatórios (OC) quando nome está preenchido - info_deps"""
        nome_filled = self.nome and self.nome.strip() != ''
        
        if nome_filled:
            cpfdep_cleaned = ''.join(filter(str.isdigit, self.cpfDep or ''))
            if not cpfdep_cleaned:
                raise ValueError("CPF do Dependente (cpfDep) é obrigatório quando Nome está preenchido")
            if not self.dtNascto or self.dtNascto.strip() == '':
                raise ValueError("Data de Nascimento (dtNascto) é obrigatória quando Nome está preenchido")
            if not self.depIRRF or self.depIRRF.strip() == '':
                raise ValueError("Indicador de Dependente IRRF (depIRRF) é obrigatório quando Nome está preenchido")
        
        return self

class InfoIRComplemCreate(BaseModel):
    dtLaudo: str
    infoDep: List[InfoDepCreate]

class S2501Create(BaseModel):
    ideEmpregador: IdeEmpregadorCreate
    evtContProc: EvtContProcCreate
    ideTrab: IdeTrabCreate
    calculoTributos: List[CalcTribCreate]
    infoCRIRRF: Optional[Union[InfoCRIRRFCreate, List[InfoCRIRRFCreate]]] = None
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
    coop: Optional[str] = 'N'
    ccp: Optional[str] = 'N'
    agro: Optional[str] = 'N'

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
    codfpas: Optional[str] = None
    cod_terc: Optional[str] = None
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
    
    @field_validator('cpffuncionario')
    @classmethod
    def validate_cpf_funcionario(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

class CalculationPreviewResult(BaseModel):
    result_calcs: List[ResultCalc]
    parcelamentos: List[Parcelamento]
    calculation_logs: Optional[List[str]] = []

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
    xml_path: Optional[str] = None
    
    @field_validator('cpfTrab')
    @classmethod
    def validate_cpf_trab(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v
    
    @field_validator('cnpjEmpr')
    @classmethod
    def validate_cnpj_empr(cls, v):
        if v:  # CNPJ é opcional
            is_valid, error_msg = doc_validators.validate_cnpj(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

class ReposWebService(BaseModel):
    model_config = orm_config
    id: int
    cnpjEmpr: Optional[str] = None
    cpfTrab: str
    processo: str
    tipo: str
    nrorecibo: Optional[str] = None
    dtenvio: Optional[Union[datetime, str]] = None
    dtrecep: Optional[Union[datetime, str]] = None
    status: Optional[str] = None
    ocorr: Optional[str] = None
    xml_path: Optional[str] = None
    tem_retorno_s5501: Optional[bool] = False
    
    @field_serializer('dtenvio', 'dtrecep')
    def serialize_datetime(self, value: Union[datetime, str, None]) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, datetime):
            return value.isoformat()
        return value


# --- Parcelamento IRRF Schemas ---

class ParcelamentoIRRFRequest(BaseModel):
    """Request para calcular parcelamento IRRF"""
    cpfTrab: str
    tipo_parcelamento: str  # 'art916' ou 'judicial'
    num_parcelas: Optional[int] = 7  # Default 7 para art916, configurável para judicial
    
    @field_validator('tipo_parcelamento')
    @classmethod
    def validate_tipo(cls, v):
        if v not in ['art916', 'judicial']:
            raise ValueError("tipo_parcelamento deve ser 'art916' ou 'judicial'")
        return v
    
    @field_validator('cpfTrab')
    @classmethod
    def validate_cpf(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v


class ParcelaItem(BaseModel):
    """Item de parcela individual"""
    nro_parcela: int
    per_apur_pgto: str
    vrRendTrib: float = 0.0
    vrRendTrib13: float = 0.0
    vrRendMoleGrave: float = 0.0
    vrRendMoleGrave13: float = 0.0
    vrRendIsen65: float = 0.0
    vrRendIsen65Dec: float = 0.0
    vrJurosMora: float = 0.0
    vrJurosMora13: float = 0.0
    vlrRendIsenNTrib: float = 0.0
    descRendimentoIsenNTrib: Optional[str] = None
    vrPrevOficial: float = 0.0
    vrPrevOficial13: float = 0.0
    vrCR: float = 0.0
    vrCR13: float = 0.0
    tpCR: Optional[int] = None


class GrupoParcelamento(BaseModel):
    """Um grupo de parcelamento (corresponde a um InfoCRIRRF)"""
    grupo_id: int
    tpCR: Optional[int] = None
    descricao_cr: Optional[str] = None
    parcelas: List[ParcelaItem]
    totais: dict


class ParcelamentoIRRFResponse(BaseModel):
    """Response com resultado do cálculo de parcelamento"""
    cpfTrab: str
    tipo_parcelamento: str
    num_parcelas: int
    grupos: List[GrupoParcelamento]
    total_geral: dict


class SalvarParcelamentoRequest(BaseModel):
    """Request para salvar parcelamento IRRF no banco de dados"""
    cpfTrab: str
    tipo_parcelamento: str  # 'art916' ou 'judicial'
    grupos: List[GrupoParcelamento]
    
    @field_validator('tipo_parcelamento')
    @classmethod
    def validate_tipo(cls, v):
        if v not in ['art916', 'judicial']:
            raise ValueError("tipo_parcelamento deve ser 'art916' ou 'judicial'")
        return v
    
    @field_validator('cpfTrab')
    @classmethod
    def validate_cpf(cls, v):
        if v:
            is_valid, error_msg = doc_validators.validate_cpf(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v


# --- Cálculo Prévio de Parcelamento IRRF ---

class InfoCRIRRFPreview(BaseModel):
    """Dados de InfoCRIRRF para cálculo prévio"""
    tpCR: Optional[int] = None
    vrCR: Optional[float] = 0.0
    vrCR13: Optional[float] = 0.0


class InfoIRPreview(BaseModel):
    """Dados de InfoIR para cálculo prévio"""
    vrRendTrib: Optional[float] = 0.0
    vrRendTrib13: Optional[float] = 0.0
    vrRendMoleGrave: Optional[float] = 0.0
    vrRendMoleGrave13: Optional[float] = 0.0
    vrRendIsen65: Optional[float] = 0.0
    vrRendIsen65Dec: Optional[float] = 0.0
    vrJurosMora: Optional[float] = 0.0
    vrJurosMora13: Optional[float] = 0.0
    vlrRendIsenNTrib: Optional[float] = 0.0
    descRedimentolsenNTrib: Optional[str] = None
    vrPrevOficial: Optional[float] = 0.0
    vrPrevOficial13: Optional[float] = 0.0


class GrupoCRIRRFPreview(BaseModel):
    """Um grupo de InfoCRIRRF com seu InfoIR para cálculo prévio"""
    infoCRIRRF: InfoCRIRRFPreview
    infoIR: Optional[InfoIRPreview] = None


class ParcelamentoPreviewRequest(BaseModel):
    """Request para cálculo prévio de parcelamento IRRF (sem buscar do banco)"""
    tipo_parcelamento: str  # 'art916' ou 'judicial'
    num_parcelas: Optional[int] = 7
    per_apur_pgto: str  # Período base MM/YYYY
    grupos: List[GrupoCRIRRFPreview]
    
    @field_validator('tipo_parcelamento')
    @classmethod
    def validate_tipo(cls, v):
        if v not in ['art916', 'judicial']:
            raise ValueError("tipo_parcelamento deve ser 'art916' ou 'judicial'")
        return v

# ============================================================================
# SCHEMAS DE CORREÇÃO MONETÁRIA (SELIC + MULTA)
# ============================================================================
