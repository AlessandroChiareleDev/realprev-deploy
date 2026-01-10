# 📨 RESPOSTA S-2500 - RODADA 5

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-05  

---

## 📦 INVENTÁRIO COMPLETO DOS ARQUIVOS

Estes são TODOS os arquivos do S-2500 que vocês vão precisar. 
Vou enviar **um de cada vez** conforme forem pedindo.

### 🔷 BACKEND (Python/FastAPI)

| # | Arquivo | Descrição | Prioridade |
|---|---------|-----------|------------|
| 1 | `python-backend/models.py` | Company, Employee, CalcTrib, CNAE, FPAS | 🔴 ALTA |
| 2 | `python-backend/schemas.py` | Pydantic schemas | 🔴 ALTA |
| 3 | `serpro_service.py` | Integração SERPRO OAuth2 | 🔴 ALTA |
| 4 | `python-backend/routes/s2500_routes.py` | Rotas companies, employees, drafts | 🟡 MÉDIA |
| 5 | `python-backend/routes/serpro_routes.py` | Rotas SERPRO | 🟡 MÉDIA |
| 6 | `python-backend/services/s2500_draft_service.py` | CRUD drafts MongoDB | 🟡 MÉDIA |
| 7 | `database.py` | Conexão SQLite + MongoDB | 🟢 BAIXA |
| 8 | `credential_service.py` | Gerenciamento credenciais | 🟢 BAIXA |

### 🔷 FRONTEND (React)

| # | Arquivo | Descrição | Prioridade |
|---|---------|-----------|------------|
| 9 | `S2500Wizard/index.jsx` | WizardContext + auto-save | 🔴 ALTA |
| 10 | `S2500Wizard/Step5Board.jsx` | Bases de cálculo (2008 linhas!) | 🔴 ALTA |
| 11 | `S2500Wizard/steps/Step1EventInfo.jsx` | indRetif, tpAmb, procEmi | 🟡 MÉDIA |
| 12 | `S2500Wizard/steps/Step2EmployerInfo.jsx` | tpInsc, nrInsc | 🟡 MÉDIA |
| 13 | `S2500Wizard/steps/Step3ProcessInfo.jsx` | origem, nrProcTrab | 🟡 MÉDIA |
| 14 | `S2500Wizard/steps/Step4WorkerInfo.jsx` | cpfTrab, nmTrab | 🟡 MÉDIA |
| 15 | `Dashboard/CompanyForm.jsx` | Cadastro empresa + SERPRO | 🟡 MÉDIA |
| 16 | `Dashboard/EmployeeForm.jsx` | Cadastro funcionário + SERPRO | 🟡 MÉDIA |
| 17 | `services/serproApi.ts` | Frontend SERPRO service | 🟢 BAIXA |

### 🔷 CONFIGURAÇÕES

| # | Arquivo | Descrição | Prioridade |
|---|---------|-----------|------------|
| 18 | `.env.example` | Variáveis de ambiente | 🟢 BAIXA |
| 19 | `docker-compose.yml` | MongoDB container | 🟢 BAIXA |

---

## 📤 RODADA 5: MODELS.PY

Começando pelo mais importante - os models:

```python
# python-backend/models.py

from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey,
    DateTime, DECIMAL, Date, PrimaryKeyConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime
import database

# ============================================================================
# EMPRESA
# ============================================================================

class Company(database.Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    razao_social = Column(String(255), nullable=False)
    nome_fantasia = Column(String(255))
    
    # Endereço
    cep = Column(String(8))
    logradouro = Column(String(255))
    numero = Column(String(10))
    complemento = Column(String(100))
    bairro = Column(String(100))
    municipio = Column(String(100))
    uf = Column(String(2))
    
    # Contato
    telefone = Column(String(20))
    email = Column(String(255))
    
    # ═══════════════════════════════════════════════════════
    # CAMPOS IMPORTANTES PARA S-2501:
    # ═══════════════════════════════════════════════════════
    tp_insc = Column(Integer, default=1)        # 1=CNPJ, 2=CPF
    nat_jur = Column(String(4))                 # ✅ 4 dígitos (ex: "2062")
    cod_cnae = Column(String(7))                # ✅ 7 dígitos (ex: "6201501")
    
    # Classificação Tributária
    classificacao_tributaria = Column(String(2))
    ind_coop = Column(String(1), default='N')
    ind_constr = Column(String(1), default='N')
    ind_desoneracao = Column(String(1), default='N')
    
    # Status
    ativa = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ============================================================================
# FUNCIONÁRIO
# ============================================================================

class Employee(database.Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    nome = Column(String(255), nullable=False)
    data_nascimento = Column(Date)
    
    # Dados pessoais
    sexo = Column(String(1))              # M ou F
    raca_cor = Column(Integer)            # 1-6
    estado_civil = Column(Integer)        # 1-5
    grau_instrucao = Column(String(2))
    
    # Documentos
    nis_pis_pasep = Column(String(11))
    rg = Column(String(20))
    ctps = Column(String(20))
    ctps_serie = Column(String(10))
    
    # Endereço
    cep = Column(String(8))
    logradouro = Column(String(255))
    numero = Column(String(10))
    bairro = Column(String(100))
    municipio = Column(String(100))
    uf = Column(String(2))
    
    # Contato
    telefone = Column(String(20))
    email = Column(String(255))
    
    # ═══════════════════════════════════════════════════════
    # VÍNCULO COM EMPRESA:
    # ═══════════════════════════════════════════════════════
    company_id = Column(Integer, ForeignKey("companies.id"))
    matricula = Column(String(30))
    data_admissao = Column(Date)
    cargo = Column(String(255))
    cbo = Column(String(6))
    salario = Column(DECIMAL(14, 2))
    tipo_contrato = Column(Integer)       # 1-Indeterminado, 2-Determinado
    
    # Status
    ativo = Column(Boolean, default=True)
    data_desligamento = Column(Date, nullable=True)
    motivo_desligamento = Column(String(2), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamento
    company = relationship("Company")


# ============================================================================
# TABELAS DE CÁLCULO (usadas pelo motor S-2501)
# ============================================================================

class Cnae(database.Base):
    """CNAE com FPAS e RAT"""
    __tablename__ = 'cnae'
    
    codcnae = Column(String(7), nullable=False)    # 7 dígitos
    codfpas = Column(String(3), nullable=False)    # Código FPAS
    rat = Column(DECIMAL(5, 4), nullable=False)    # Alíquota RAT
    descr_ativ = Column(String(200))
    
    __table_args__ = (
        PrimaryKeyConstraint('codcnae', 'codfpas'),
    )


class Fpas(database.Base):
    """Alíquotas de contribuição por FPAS"""
    __tablename__ = 'fpas'
    
    id = Column(Integer, primary_key=True)
    codfpas = Column(String(3), nullable=False)
    tipo_contribuicao = Column(String(70))
    percentual = Column(DECIMAL(5, 4))
    cod_receita = Column(String(6))
    cod_terc = Column(String(4))
    # Flags
    coop = Column(String(1), default='N')
    op_port = Column(String(1), default='N')
    se_pf = Column(String(1), default='N')
    pj = Column(String(1), default='N')
    agro = Column(String(1), default='N')


class Gilrat(database.Base):
    """GILRAT - Grau de Incidência"""
    __tablename__ = 'gilrat'
    
    codtp = Column(String(2), primary_key=True)
    tpempresa = Column(String(150))
    codreceita = Column(String(7))
```

---

## ⏭️ PRÓXIMA RODADA

Peçam o próximo arquivo da lista! Sugestão:
- **schemas.py** (validações Pydantic)
- **serpro_service.py** (integração SERPRO)
- **Step5Board.jsx** (bases de cálculo)

**Uma coisa de cada vez! 🚀**
