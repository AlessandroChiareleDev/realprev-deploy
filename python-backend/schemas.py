from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import date


# This config allows Pydantic to create models from ORM objects
orm_config = ConfigDict(from_attributes=True)

# --- Schemas for data coming FROM the frontend (Create Schemas) ---
# These match the structure of the React form state, where most things are strings

class IdeEmpregadorCreate(BaseModel):
    tplnsc: str
    nrinsc: str
    codCNAE: str
    natJur: str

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

class InfoCRContribCreate(BaseModel):
    tpCR: str
    vrCR: str
    descrRec: str

class CalcTribCreate(BaseModel):
    perRef: str
    vrBcCpMensal: str
    vrBcCp13: str
    infoCRContrib: List[InfoCRContribCreate]

class InfoCRIRRFCreate(BaseModel):
    tpCR: str
    vrCR: str
    vrCR13: str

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

class InfoRRACreate(BaseModel):
    descRRA: str
    qtdMesesRRA: str

class DespProcJudCreate(BaseModel):
    vlrDespCustas: str
    vlrDespAdvogados: str

class IdeAdvCreate(BaseModel):
    tplnsc: str
    nrlnsc: str
    vlrAdv: str

class RendIsen0561Create(BaseModel):
    vlrDiarias: str
    vlrAjudaCusto: str
    vlrindResContrato: str
    vlrAbonoPec: str
    vlrAuxMoradia: str

class DedDepenCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrDeducao: str

class PenAlimCreate(BaseModel):
    tpRend: str
    cpfDep: str
    vlrPensao: str

class InfoProcRetCreate(BaseModel):
    tpProcRet: str
    nrProcRet: str

class InfoValoresCreate(BaseModel):
    indApuracao: str
    vlrNRetido: str
    vlrDepJud: str
    vlrCmpAnoCal: str
    vlrCmpAnoAnt: str
    vlrRendSusp: str

class DedSuspCreate(BaseModel):
    indTpDeducao: str
    vlrDedSusp: str

class BenefPenCreate(BaseModel):
    cpfDep: str
    vlrDepenSusp: str

class InfoDepCreate(BaseModel): # Moved this class definition here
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
    infoCRIRRF: InfoCRIRRFCreate
    infoIR: InfoIRCreate
    infoRRA: InfoRRACreate
    despProcJud: DespProcJudCreate
    ideAdv: IdeAdvCreate
    rendIsen0561: RendIsen0561Create
    dedDepen: DedDepenCreate
    penAlim: PenAlimCreate
    infoProcRet: InfoProcRetCreate
    infoValores: InfoValoresCreate
    dedSusp: List[DedSuspCreate]
    benefPen: List[BenefPenCreate]
    infoIRComplem: InfoIRComplemCreate

# --- Schemas for data going TO the frontend (Read Schemas) ---
# These match the database model types (float, int, etc.)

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
    model_config = orm_config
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
    tpDep: Optional[int] = None # Changed from str to int
    descrDep: Optional[str] = None
    tipoDepen: Optional['TipoDepen'] = None # Added relationship

class InfoIRComplem(BaseModel):
    model_config = orm_config
    id: int
    dtLaudo: Optional[date] = None
    infoDep: List[InfoDep] = []

class IdeTrab(BaseModel):
    model_config = orm_config
    id: int
    cpfTrab: str
    observacao: Optional[str] = None
    calcTribs: List[CalcTrib] = []
    infoCRIRRFs: List[InfoCRIRRF] = []
    infoIRComplem: Optional[InfoIRComplem] = None

# --- Schemas for other models ---

class TabCRPrev(BaseModel):
    model_config = orm_config
    id: int
    tpCRcod: str
    descricaoCR: str

class TipoDepen(BaseModel):
    model_config = orm_config
    id: str
    codigo: str
    descricao: str

class UserBase(BaseModel):
    username: str
    role: str
    disabled: Optional[bool] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    model_config = orm_config
    id: int


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None
