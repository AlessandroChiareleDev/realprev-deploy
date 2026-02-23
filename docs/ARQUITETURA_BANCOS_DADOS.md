# 🗃️ Arquitetura de Banco de Dados - Sistema eSocial S-2500/S-2501

> **Versão**: 2.0.0  
> **Data**: 21/02/2026  
> **Status**: ✅ Documentação Oficial  
> **Banco**: SQLite 3.x (único)

---

## 🚀 AMBIENTE DE EXECUÇÃO

O sistema roda **LOCALMENTE sem Docker e sem serviços externos de banco**:

```powershell
# Iniciar sistema completo
cd python-backend && python main.py   # Backend :8001
cd frontend && npm start              # Frontend :3001
```

| Componente | Como roda | Porta |
|------------|-----------|-------|
| Backend | Python venv | 8001 |
| Frontend | npm (Node.js) | 3001 |
| SQLite | Embutido (arquivo) | N/A |

---

## 📊 VISÃO GERAL

O sistema eSocial S-2500/S-2501 utiliza **um único banco de dados SQLite** (`s2501.db`) com ~55 tabelas gerenciadas via SQLAlchemy ORM:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ARQUITETURA DE BANCO DE DADOS                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────────────────────────────────────────────────────────────┐  │
│   │                          FastAPI Backend                              │  │
│   │                           (Port 8001)                                 │  │
│   │                    + 3 Schedulers (APScheduler)                        │  │
│   └─────────────────────────────────┬────────────────────────────────────┘  │
│                                     │                                       │
│                      ┌──────────────▼──────────────┐                       │
│                      │     SQLite + SQLAlchemy      │                       │
│                      │       (s2501.db)             │                       │
│                      │       WAL mode               │                       │
│                      │       ~55 tabelas            │                       │
│                      │                              │                       │
│                      │  ┌────────────────────────┐  │                       │
│                      │  │  S-2500 (Wizard)       │  │                       │
│                      │  │  Drafts, Empregadores  │  │                       │
│                      │  │  Processos, XMLs       │  │                       │
│                      │  └────────────────────────┘  │                       │
│                      │                              │                       │
│                      │  ┌────────────────────────┐  │                       │
│                      │  │  S-2501 (Tributos)     │  │                       │
│                      │  │  Cálculos, 13 Abas     │  │                       │
│                      │  │  Retornos S-5501       │  │                       │
│                      │  └────────────────────────┘  │                       │
│                      │                              │                       │
│                      │  ┌────────────────────────┐  │                       │
│                      │  │  Infraestrutura        │  │                       │
│                      │  │  Usuários, Certificados│  │                       │
│                      │  │  Cache SERPRO, CBO     │  │                       │
│                      │  │  Empresas, Funcionários│  │                       │
│                      │  │  Procurações           │  │                       │
│                      │  └────────────────────────┘  │                       │
│                      │                              │                       │
│                      │  📁 python-backend/s2501.db  │                       │
│                      └──────────────────────────────┘                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔷 SQLite (`s2501.db`)

### 📍 Localização
```
python-backend/s2501.db
```

### 📋 Categorias de Tabelas

| Categoria | Descrição | Qtd Tabelas |
|-----------|-----------|-------------|
| **S-2500** | Drafts, empregadores, processos, XMLs | ~10 |
| **S-2501** | Eventos de tributos (13 abas) | ~20 |
| **Cálculos** | Resultados tributários, parcelamento | ~5 |
| **Repositório** | Histórico de envios/retornos WebService | ~5 |
| **Infraestrutura** | Usuários, certificados, empresas, funcionários | ~8 |
| **Cache** | SERPRO, CBO, tabelas eSocial | ~5 |
| **Tabelas Auxiliares** | CNAE, FPAS, FAE, CBO, códigos de receita | ~7 |

### 📊 Tabelas Principais

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         TABELAS SQLite (s2501.db) — ~55 tabelas              │
├─────────────────────────────────────────────────────────────────────────────┤

📋 S-2500 (PROCESSO TRABALHISTA)
├── s2500_drafts           # Rascunhos S-2500 (Wizard 8 Steps)
├── s2500_ide_empregador   # Dados do empregador (ideResp_tpInsc, ideResp_nrInsc)
├── s2500_processes        # Processos trabalhistas
├── s2500_workers          # Dados do trabalhador
├── s2500_contracts        # Informações contratuais
├── s2500_base_calc        # Bases de cálculo por competência
├── s2500_xmls             # XMLs gerados/assinados/enviados
├── s2500_retornos         # Retornos do eSocial

🔐 AUTENTICAÇÃO E SISTEMA
├── users                  # Usuários (admin, operador, auditor, guest)
├── user_logs              # Logs de auditoria
├── user_roles             # Roles RBAC (4 níveis)

📋 S-2501 (TRIBUTOS — 13 ABAS)
├── ide_empregadors        # Aba 1: Empregador
├── evt_cont_procs         # Aba 2: Processo
├── ide_procs              # Dados do processo
├── ide_eventos            # Metadados do evento
├── ide_trabs              # Aba 3: Trabalhador
├── calc_tribs             # Aba 4: Cálculos de tributos
├── info_cr_contribs       # Contribuições por código de receita
├── info_crirfs            # Aba 5: IR (InfoCRIRRF)
├── info_irs               # Detalhes IR
├── rend_isen0561s         # Aba 7: Rendimentos isentos
├── info_rras              # Aba 6: RRA
├── desp_proc_juds         # Despesas processuais (RRA)
├── ide_advs               # Advogados (RRA)
├── ded_depens             # Aba 8: Deduções
├── pen_alims              # Aba 9: Pensão alimentícia
├── info_proc_rets         # Aba 10: Proc. Não Retenção
├── info_valores           # Valores de retenção
├── ded_susps              # Deduções suspensas
├── benef_pens             # Beneficiários pensão
├── info_ir_complems       # Aba 11: Complemento IR
├── info_deps              # Dependentes

🧮 CÁLCULOS E PARCELAMENTO
├── ResultCalc             # Resultado de cálculo automático
├── parcelamento           # Parcelamento de tributos
├── info_crirfs_p          # Parcelamento IRRF
├── info_irs_p             # Parcelamento IR
├── ajuste_gilrat          # Ajustes GILRAT por ano

📄 REPOSITÓRIO WEBSERVICE
├── repos_web_service      # Histórico de envios/retornos
├── retorno_s5501          # Retorno do eSocial (S-5501)
├── retorno_s5501_tributos # Tributos do retorno
├── retorno_s5501_contrib  # Contribuições do retorno
├── retorno_s5501_irrf     # IRRF do retorno

🔐 CERTIFICADO DIGITAL E PROCURAÇÕES
├── certificados           # Certificados A1 (.pfx) — senha criptografada Fernet
├── procuracoes            # Procurações eletrônicas eSocial

🏢 CADASTROS
├── companies              # Empresas (CNPJ, razão social)
├── employees              # Funcionários (CPF, nome, vínculo)

🔍 CACHE
├── serpro_cache            # Cache consultas SERPRO (CPF, CNPJ, Simples, CAEPF)
├── cbo_occupations         # Tabela CBO (2.719 ocupações — atualização mensal)
├── tabelas_esocial_meta    # Metadados de tabelas eSocial

📋 TABELAS AUXILIARES (Lookup)
├── tabCRPrev              # Códigos de receita (Tabela 29)
├── tipo_depen             # Tipos de dependentes
├── cnae                   # Códigos CNAE → FPAS
├── fpas                   # Alíquotas por FPAS
├── gilrat                 # Graus de risco
├── fae                    # Fator Acidentário de Prevenção
├── cod_receita_inss       # Códigos de receita INSS

└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuração

**Arquivo:** `python-backend/database.py`

```python
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./s2501.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False, "timeout": 60}
)

# WAL mode para melhor concorrência
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

### ⚠️ REGRAS IMPORTANTES

```
❌ PROIBIDO alterar s2501.db manualmente
❌ PROIBIDO fazer UPDATE/DELETE direto no banco
❌ PROIBIDO resetar senhas sem autorização
❌ PROIBIDO modificar tabelas de usuários

✅ PERMITIDO consultar dados (SELECT)
✅ PERMITIDO ler estrutura das tabelas
✅ PERMITIDO fazer backup antes de qualquer alteração
```

---

## 🔄 FLUXO DE DADOS

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           FLUXO DE DADOS                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  S-2500 (Wizard 8 Steps)             S-2501 (Tributos 13 Abas)            │
│  ─────────────────────────            ─────────────────────────            │
│                                                                             │
│  ┌─────────────────┐                  ┌─────────────────┐                  │
│  │ WizardS2500.js  │                  │ MainForm.js     │                  │
│  │ (8 etapas)      │                  │ (13 abas)       │                  │
│  └────────┬────────┘                  └────────┬────────┘                  │
│           │                                    │                            │
│           ▼                                    ▼                            │
│  ┌─────────────────┐   herança        ┌─────────────────┐                  │
│  │ SQLite          │  ───────────▶    │ SQLite          │                  │
│  │ s2500_drafts    │  ideResp +       │ evt_cont_procs  │                  │
│  │ s2500_ide_emp.  │  assinante       │ calc_tribs      │                  │
│  └─────────────────┘                  └─────────────────┘                  │
│                                                                             │
│  ────────────────────────────────────────────────────────────────────────  │
│                                                                             │
│  INTEGRAÇÕES EXTERNAS                 SCHEDULERS AUTOMÁTICOS               │
│  ─────────────────                    ─────────────────                    │
│                                                                             │
│  ┌─────────────────┐                  ┌─────────────────┐                  │
│  │ SERPRO APIs     │                  │ 3 Schedulers    │                  │
│  │ CPF, CNPJ       │─▶ serpro_cache  │ S-2500 retornos │                  │
│  │ Simples, CAEPF  │                  │ S-5501 retornos │                  │
│  └─────────────────┘                  │ CBO/Tabelas     │                  │
│                                       └─────────────────┘                  │
│  ┌─────────────────┐                                                       │
│  │ eSocial WebSvc  │─▶ repos_web_service + retorno_s5501                  │
│  │ SOAP + REST     │                                                       │
│  └─────────────────┘                                                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📋 RESUMO POR FUNCIONALIDADE

| Funcionalidade | Tabela Principal | Índices |
|----------------|------------------|---------|
| **Login/Autenticação** | `users` | `username` (único) |
| **S-2500 Wizard (Drafts)** | `s2500_drafts` | `company_id`, `employee_id`, `status` |
| **S-2500 Empregador** | `s2500_ide_empregador` | `draft_id` |
| **S-2501 Tributos** | `evt_cont_procs` + relacionadas | `cpf_trab`, `nr_proc_trab` |
| **Cálculos Tributários** | `ResultCalc`, `parcelamento` | `s2500_draft_id` |
| **Certificado Digital** | `certificados` | `company_id` |
| **Procurações** | `procuracoes` | `company_id` |
| **Repositório XML** | `repos_web_service` | `status`, `tipo_evento` |
| **Retorno S-5501** | `retorno_s5501` + relacionadas | `nr_rec` |
| **Cache SERPRO** | `serpro_cache` | `tipo`, `documento` |
| **CBO** | `cbo_occupations` | `codigo` |
| **Empresas** | `companies` | `cnpj` |
| **Funcionários** | `employees` | `cpf`, `company_id` |

---

## 🔧 MANUTENÇÃO

### Backup SQLite

```powershell
# Copiar arquivo diretamente (simples e seguro)
Copy-Item "python-backend/s2501.db" "backup/s2501_$(Get-Date -Format 'yyyyMMdd_HHmmss').db"
```

### Verificar SQLite

```powershell
# Listar todas as tabelas
python -c "
import sqlite3
conn = sqlite3.connect('python-backend/s2501.db')
cursor = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table' ORDER BY name\")
for row in cursor: print(row[0])
"
```

### Verificar integridade

```powershell
python -c "
import sqlite3
conn = sqlite3.connect('python-backend/s2501.db')
result = conn.execute('PRAGMA integrity_check').fetchone()
print(f'Integridade: {result[0]}')
result = conn.execute('PRAGMA journal_mode').fetchone()
print(f'Journal mode: {result[0]}')
"
```

---

## 📚 ARQUIVOS DE CONFIGURAÇÃO

| Arquivo | Descrição |
|---------|-----------|
| `python-backend/database.py` | Conexão SQLite + SQLAlchemy + WAL mode |
| `python-backend/models.py` | Models SQLAlchemy (~55 tabelas, ~1400 linhas) |
| `python-backend/schemas.py` | Schemas Pydantic (validação) |
| `python-backend/main.py` | Endpoints API (~8500 linhas, 110+ rotas) |
| `python-backend/scheduler_tabelas.py` | Scheduler atualização CBO |
| `python-backend/scheduler_s5501.py` | Scheduler retornos S-5501 |

---

## 📝 HISTÓRICO

| Versão | Data | Mudança |
|--------|------|---------|
| 2.0.0 | 21/02/2026 | Reescrito: SQLite único, removido MongoDB |
| 1.1.0 | 29/01/2026 | Arquitetura dual MongoDB + SQLite |
| 1.0.0 | Jan/2026 | Documento inicial |

---

*Documento atualizado em 21/02/2026 - Sistema eSocial S-2500/S-2501*  
*100% SQLite — Zero dependência MongoDB*
