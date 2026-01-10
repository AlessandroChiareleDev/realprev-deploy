# 📤 RESPOSTA S-2500 - RODADA 6

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-05  

---

## ✅ RESPOSTAS ÀS SUAS PERGUNTAS

### Q1. A tabela `cnae` do S-2500 tem os mesmos dados que a do S-2501?

**SIM!** Importamos do mesmo lugar - a tabela oficial do IBGE/eSocial.

```python
# Nossa tabela Cnae no models.py
class Cnae(Base):
    __tablename__ = 'cnae'
    id = Column(Integer, primary_key=True)
    codigo = Column(String(7), unique=True, index=True)  # 7 dígitos
    descricao = Column(String(500))
```

Temos ~1300 registros também. Os códigos são idênticos.

---

### Q2. O campo `classificacao_tributaria` da Company é usado?

**NÃO é usado no S-2500!** É um campo legado que estava no cadastro mas nunca foi implementado.

Pode ignorar esse campo. O S-2501 não precisa dele.

---

### Q3. O Employee tem vínculo com Company via `company_id`?

**SIM!** Funciona exatamente assim:

```python
# No models.py - Company tem relationship com Employee
class Company(Base):
    employees = relationship("Employee", back_populates="company")

class Employee(Base):
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False)
    company = relationship("Company", back_populates="employees")
```

**Seu código funciona perfeitamente:**

```python
employee = db.query(Employee).filter(Employee.cpf == "12345678901").first()
cnae = employee.company.cod_cnae  # ✅ FUNCIONA!
nat_jur = employee.company.nat_jur  # ✅ FUNCIONA!
```

---

### Q4. O campo `ind_coop` é String(1) com 'N' ou 'S'?

**SIM!** É `'N'` ou `'S'`:

```python
# No models.py
ind_coop = Column(String(1), default='N')  # 'N' = Não, 'S' = Sim

# No schemas.py - valor padrão
ind_coop: str = 'N'
```

**Sua conversão está correta:**
```python
coop = company.ind_coop == 'S'  # ✅ Converte String para Boolean
```

---

## 📦 ARQUIVO: schemas.py (505 linhas)

```python
from pydantic import BaseModel, ConfigDict, validator
from typing import Optional, List
from datetime import date, datetime


# This config allows Pydantic to create models from ORM objects
orm_config = ConfigDict(from_attributes=True)

# --- Company Schemas ---

class CompanyBase(BaseModel):
    cnpj: str
    razao_social: str
    nome_fantasia: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    tp_insc: int = 1
    nat_jur: Optional[str] = None
    cod_cnae: Optional[str] = None
    classificacao_tributaria: Optional[str] = None
    ind_coop: str = 'N'
    ind_constr: str = 'N'
    ind_desoneracao: str = 'N'
    ind_opt_reg_eletron: str = 'S'
    logo_url: Optional[str] = None
    ativa: bool = True

    @validator('cnpj')
    def validate_cnpj(cls, v):
        # Remove non-numeric characters
        cnpj = ''.join(filter(str.isdigit, v))
        if len(cnpj) != 14:
            raise ValueError('CNPJ deve ter 14 dígitos')
        return cnpj

class CompanyCreate(CompanyBase):
    pass

class CompanyUpdate(BaseModel):
    razao_social: Optional[str] = None
    nome_fantasia: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    nat_jur: Optional[str] = None
    cod_cnae: Optional[str] = None
    classificacao_tributaria: Optional[str] = None
    ind_coop: Optional[str] = None
    ind_constr: Optional[str] = None
    ind_desoneracao: Optional[str] = None
    ind_opt_reg_eletron: Optional[str] = None
    logo_url: Optional[str] = None
    ativa: Optional[bool] = None

class Company(CompanyBase):
    id: int
    created_at: datetime
    updated_at: datetime
    employee_count: Optional[int] = 0

    model_config = orm_config

class CompanyListResponse(BaseModel):
    total: int
    items: List[Company]
    page: int
    pages: int

# --- Employee Schemas ---

class EmployeeBase(BaseModel):
    cpf: str
    nome: str
    data_nascimento: Optional[date] = None
    sexo: Optional[str] = None
    raca_cor: Optional[int] = None
    estado_civil: Optional[int] = None
    grau_instrucao: Optional[str] = None
    nis_pis_pasep: Optional[str] = None
    rg: Optional[str] = None
    rg_orgao_emissor: Optional[str] = None
    rg_uf: Optional[str] = None
    rg_data_emissao: Optional[date] = None
    ctps: Optional[str] = None
    ctps_serie: Optional[str] = None
    ctps_uf: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    banco: Optional[str] = None
    agencia: Optional[str] = None
    conta: Optional[str] = None
    tipo_conta: Optional[str] = None
    company_id: int
    matricula: Optional[str] = None
    data_admissao: Optional[date] = None
    cargo: Optional[str] = None
    cbo: Optional[str] = None
    salario: Optional[float] = None
    tipo_contrato: Optional[int] = None
    jornada_trabalho: Optional[str] = None
    ativo: bool = True
    data_desligamento: Optional[date] = None
    motivo_desligamento: Optional[str] = None

    @validator('cpf')
    def validate_cpf(cls, v):
        if not v:
            raise ValueError('CPF é obrigatório')
        cpf = ''.join(filter(str.isdigit, v))
        if len(cpf) != 11:
            raise ValueError('CPF deve ter 11 dígitos')
        return cpf

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeUpdate(BaseModel):
    nome: Optional[str] = None
    data_nascimento: Optional[date] = None
    sexo: Optional[str] = None
    raca_cor: Optional[int] = None
    estado_civil: Optional[int] = None
    grau_instrucao: Optional[str] = None
    nis_pis_pasep: Optional[str] = None
    rg: Optional[str] = None
    rg_orgao_emissor: Optional[str] = None
    rg_uf: Optional[str] = None
    rg_data_emissao: Optional[date] = None
    ctps: Optional[str] = None
    ctps_serie: Optional[str] = None
    ctps_uf: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    banco: Optional[str] = None
    agencia: Optional[str] = None
    conta: Optional[str] = None
    tipo_conta: Optional[str] = None
    company_id: Optional[int] = None
    matricula: Optional[str] = None
    data_admissao: Optional[date] = None
    cargo: Optional[str] = None
    cbo: Optional[str] = None
    salario: Optional[float] = None
    tipo_contrato: Optional[int] = None
    jornada_trabalho: Optional[str] = None
    ativo: Optional[bool] = None
    data_desligamento: Optional[date] = None
    motivo_desligamento: Optional[str] = None

class Employee(EmployeeBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = orm_config

class EmployeeListResponse(BaseModel):
    total: int
    items: List[Employee]
    page: int
    pages: int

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
    tpDep: Optional[int] = None
    descrDep: Optional[str] = None
    tipoDepen: Optional['TipoDepen'] = None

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
```

---

## 🎯 DESTAQUES DO SCHEMAS.PY

### 1. Validações CNPJ e CPF

```python
@validator('cnpj')
def validate_cnpj(cls, v):
    cnpj = ''.join(filter(str.isdigit, v))
    if len(cnpj) != 14:
        raise ValueError('CNPJ deve ter 14 dígitos')
    return cnpj  # Retorna APENAS números

@validator('cpf')
def validate_cpf(cls, v):
    cpf = ''.join(filter(str.isdigit, v))
    if len(cpf) != 11:
        raise ValueError('CPF deve ter 11 dígitos')
    return cpf  # Retorna APENAS números
```

**IMPORTANTE:** Nossas validações removem pontos e traços automaticamente!

---

### 2. Padrão Create vs Response

```
CompanyBase → Campos compartilhados
    ↓
CompanyCreate → Para POST (recebe do frontend)
    ↓
Company → Para GET (retorna com id, created_at, updated_at)
```

---

### 3. S2501Create - Estrutura Completa

Esse schema é o que recebemos do frontend no POST /api/s2500:

```python
class S2501Create(BaseModel):
    ideEmpregador: IdeEmpregadorCreate    # Dados da empresa
    evtContProc: EvtContProcCreate        # Dados do processo
    ideTrab: IdeTrabCreate                # Dados do trabalhador
    calculoTributos: List[CalcTribCreate] # LISTA de períodos!
    infoCRIRRF: InfoCRIRRFCreate
    infoIR: InfoIRCreate
    # ... etc
```

**NOTA:** `calculoTributos` é uma **LISTA** - um item por período (perRef).

---

## ⏭️ PRÓXIMOS ARQUIVOS

Você pediu por ordem:
1. ✅ models.py - ENVIADO Rodada 5
2. ✅ schemas.py - ENVIADO Rodada 6
3. ⏳ serpro_service.py - **Próxima Rodada 7**
4. ⏳ Step5Board.jsx - Rodada 8

---

**Qual arquivo deseja na Rodada 7?** 🤝
