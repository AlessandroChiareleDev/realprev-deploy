# 🗃️ Arquitetura de Bancos de Dados - Sistema eSocial S-2500/S-2501

> **Versão**: 1.1.0  
> **Data**: 29/01/2026  
> **Status**: ✅ Documentação Oficial  
> **Ambiente**: Local (sem Docker)

---

## 🚀 AMBIENTE DE EXECUÇÃO

O sistema roda **LOCALMENTE sem Docker**:

```powershell
# Iniciar sistema completo
.\start-local.ps1
```

| Componente | Como roda | Porta |
|------------|-----------|-------|
| MongoDB | Serviço Windows | 27017 |
| Backend | Python venv | 8001 |
| Frontend | npm (Node.js) | 5173 |

---

## 📊 VISÃO GERAL

O sistema eSocial S-2500/S-2501 utiliza **2 bancos de dados distintos**, cada um com responsabilidades específicas:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ARQUITETURA DE BANCOS DE DADOS                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────────────────────────────────────────────────────────────┐  │
│   │                          FastAPI Backend                              │  │
│   │                           (Port 8001)                                 │  │
│   └─────────────────────────┬──────────────────────┬─────────────────────┘  │
│                             │                      │                        │
│              ┌──────────────▼──────────┐ ┌────────▼───────────┐            │
│              │       MongoDB           │ │      SQLite        │            │
│              │    (Motor + PyMongo)    │ │   (SQLAlchemy)     │            │
│              │                         │ │                    │            │
│              │  ┌───────────────────┐  │ │  ┌──────────────┐  │            │
│              │  │    S-2500         │  │ │  │   S-2501     │  │            │
│              │  │  Wizard 8 Steps   │  │ │  │  13 Abas     │  │            │
│              │  │  Processo Trab.   │  │ │  │  Tributos    │  │            │
│              │  └───────────────────┘  │ │  └──────────────┘  │            │
│              │                         │ │                    │            │
│              │  ┌───────────────────┐  │ │  ┌──────────────┐  │            │
│              │  │  Cache SERPRO     │  │ │  │  Usuários    │  │            │
│              │  │  CPF, CNPJ,       │  │ │  │  Login/Auth  │  │            │
│              │  │  Simples, CAEPF   │  │ │  │  Permissões  │  │            │
│              │  └───────────────────┘  │ │  └──────────────┘  │            │
│              │                         │ │                    │            │
│              │  ┌───────────────────┐  │ │  ┌──────────────┐  │            │
│              │  │  Empresas/Func.   │  │ │  │  Certificado │  │            │
│              │  │  (S-2500 context) │  │ │  │  Digital A1  │  │            │
│              │  └───────────────────┘  │ │  └──────────────┘  │            │
│              │                         │ │                    │            │
│              │ 📍 localhost:27017      │ │ 📁 s2501.db       │            │
│              └─────────────────────────┘ └────────────────────┘            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔷 1. SQLite (`s2501.db`)

### 📍 Localização
```
python-backend/s2501.db
```

### 📋 Responsabilidades

| Categoria | Descrição |
|-----------|-----------|
| **Sistema S-2501** | Todos os dados de eventos de tributos |
| **Autenticação** | Login, usuários, permissões |
| **Cálculos** | Resultados de cálculos tributários |
| **Certificados** | Certificados digitais A1 |
| **Logs** | Auditoria de ações de usuários |
| **Tabelas Auxiliares** | CNAE, FPAS, FAE, TipoDepen, etc |

### 📊 Tabelas Principais

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         TABELAS SQLite (s2501.db)                            │
├─────────────────────────────────────────────────────────────────────────────┤

🔐 AUTENTICAÇÃO E SISTEMA
├── users                  # Usuários (Lobo, Xande, etc)
├── user_logs              # Logs de auditoria

📋 DADOS DO EVENTO S-2501 (13 ABAS)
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

🔐 CERTIFICADO DIGITAL
├── certificados           # Certificados A1 (.pfx)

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

### 🔧 Configuração

**Arquivo:** `python-backend/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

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

## 🍃 2. MongoDB (`esocial_system`)

### 📍 Conexão
```
mongodb://localhost:27017
Database: esocial_system
```

### 📋 Responsabilidades

| Categoria | Descrição |
|-----------|-----------|
| **Sistema S-2500** | Rascunhos, eventos, processos trabalhistas |
| **Cache SERPRO** | CPF, CNPJ, Simples Nacional, CAEPF |
| **Empresas** | Cadastro (contexto S-2500) |
| **Funcionários** | Cadastro (contexto S-2500) |
| **Autenticação** | Fallback/alternativo para users |

### 📊 Collections Principais

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       COLLECTIONS MongoDB (esocial_system)                   │
├─────────────────────────────────────────────────────────────────────────────┤

📋 EVENTOS S-2500
├── esocial_events         # Eventos S-2500 enviados
├── s2500_drafts           # Rascunhos S-2500 (Wizard)
├── s2500_worker_cache     # Cache trabalhador S-2500 → S-2501
│                          │  Chave: CPF + company_id
│                          │  Expira: 90 dias

📋 EVENTOS S-2501 (BACKUP/ALTERNATIVO)
├── s2501_events           # Eventos S-2501 processados
├── s2501_drafts           # Rascunhos S-2501

🏢 CADASTROS
├── companies              # Empresas (contexto S-2500)
├── employees              # Funcionários (contexto S-2500)
├── employee_registrations # Registros simplificados
├── employer_registrations # Registros simplificados

🔍 CACHE SERPRO (TTL: 90 dias)
├── certified_companies    # Cache empresas certificadas
├── serpro_cache           # Cache geral SERPRO
├── serpro_cpf_cache       # Cache consultas CPF
├── serpro_caepf_cache     # Cache consultas CAEPF  
├── serpro_simples_cache   # Cache Simples Nacional

🔐 AUTENTICAÇÃO (ALTERNATIVO)
├── users                  # Usuários (fallback do SQLite)

📝 AUDITORIA
├── audit_logs             # Logs de auditoria

🔑 CREDENCIAIS
├── api_credentials        # Credenciais de API

└─────────────────────────────────────────────────────────────────────────────┘
```

### 🔧 Configuração

**Arquivo:** `python-backend/mongodb_config.py`

```python
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

# Timeout curto para não travar sistema se MongoDB offline
MONGO_TIMEOUT_MS = 2000  # 2 segundos

def get_mongo_url():
    return os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')

def get_db_name():
    return os.environ.get('DATABASE_NAME', 'esocial_system')

# Cliente ASYNC (para FastAPI async)
async def get_async_client():
    return AsyncIOMotorClient(
        mongo_url,
        serverSelectionTimeoutMS=MONGO_TIMEOUT_MS,
        connectTimeoutMS=MONGO_TIMEOUT_MS
    )

# Cliente SYNC (para operações síncronas)
def get_sync_client():
    return MongoClient(
        mongo_url,
        serverSelectionTimeoutMS=MONGO_TIMEOUT_MS
    )
```

### 📊 Índices Importantes

```javascript
// esocial_events (S-2500)
db.esocial_events.createIndex({"event_id": 1}, {unique: true})
db.esocial_events.createIndex({"ideTrab.cpfTrab": 1})
db.esocial_events.createIndex({"ideEmpregador.nrInsc": 1})
db.esocial_events.createIndex({"infoProcesso.nrProcTrab": 1})
db.esocial_events.createIndex({"status": 1})

// s2500_worker_cache (Cache S-2500 → S-2501)
db.s2500_worker_cache.createIndex({"cpf": 1, "company_id": 1}, {unique: true})
db.s2500_worker_cache.createIndex({"expires_at": 1}, {expireAfterSeconds: 0})

// certified_companies (Cache SERPRO - 90 dias)
db.certified_companies.createIndex({"cnpj": 1}, {unique: true})
db.certified_companies.createIndex({"cached_at": 1}, {expireAfterSeconds: 7776000})
```

---

## 🔄 3. FLUXO DE DADOS ENTRE BANCOS

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        FLUXO DE DADOS ENTRE BANCOS                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  SISTEMA S-2500 (Wizard)              SISTEMA S-2501 (13 Abas)             │
│  ─────────────────────────            ─────────────────────────            │
│                                                                             │
│  ┌─────────────────┐                  ┌─────────────────┐                  │
│  │ Wizard Step 1-8 │                  │ MainForm.js     │                  │
│  │ (processo trab.)│                  │ (13 abas)       │                  │
│  └────────┬────────┘                  └────────┬────────┘                  │
│           │                                    │                            │
│           ▼                                    ▼                            │
│  ┌─────────────────┐                  ┌─────────────────┐                  │
│  │    MongoDB      │    ───────▶      │     SQLite      │                  │
│  │  esocial_events │   via cache      │   s2501.db      │                  │
│  │  s2500_drafts   │   trabalhador    │  evt_cont_procs │                  │
│  └─────────────────┘                  └─────────────────┘                  │
│                                                                             │
│  ────────────────────────────────────────────────────────────────────────  │
│                                                                             │
│  CACHE SERPRO                         AUTENTICAÇÃO                         │
│  ─────────────────                    ─────────────────                    │
│                                                                             │
│  ┌─────────────────┐                  ┌─────────────────┐                  │
│  │    MongoDB      │                  │     SQLite      │  ← PRINCIPAL     │
│  │  serpro_*_cache │                  │     users       │                  │
│  │  certified_     │                  └────────┬────────┘                  │
│  │    companies    │                           │                            │
│  └─────────────────┘                           ▼                            │
│           │                           ┌─────────────────┐                  │
│           │                           │    MongoDB      │  ← FALLBACK      │
│           └─────────────────────────▶ │     users       │                  │
│              TTL: 90 dias             └─────────────────┘                  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## ⚡ 4. COMPORTAMENTO DO SISTEMA

### 🟢 MongoDB ONLINE

```
✅ S-2500 Wizard funciona normalmente
✅ Cache SERPRO acelera consultas CPF/CNPJ
✅ Empresas e funcionários acessíveis
✅ Login tenta MongoDB primeiro, depois SQLite
```

### 🔴 MongoDB OFFLINE

```
✅ S-2501 funciona 100% (usa SQLite)
✅ Login funciona (fallback para SQLite)
✅ Cálculos e XMLs funcionam
⚠️ S-2500 Wizard não funciona
⚠️ Cache SERPRO não disponível (consulta API direto)
⚠️ Cadastro empresas/funcionários limitado
```

### 📝 Log de Startup

```
🚀 MongoDB pronto para uso (S-2500)
   OU
⚠️ MongoDB indisponível - Sistema funcionará apenas com SQLite (S-2501)
```

---

## 📋 5. RESUMO POR FUNCIONALIDADE

| Funcionalidade | Banco | Tabela/Collection |
|----------------|-------|-------------------|
| **Login/Autenticação** | SQLite | `users` |
| **Logs de Auditoria** | SQLite | `user_logs` |
| **Evento S-2501 completo** | SQLite | `evt_cont_procs` + relacionadas |
| **Cálculo de tributos** | SQLite | `ResultCalc`, `parcelamento` |
| **Certificado digital** | SQLite | `certificados` |
| **Repositório XML** | SQLite | `repos_web_service` |
| **Retorno S-5501** | SQLite | `retorno_s5501` + relacionadas |
| **Tabelas auxiliares** | SQLite | `cnae`, `fpas`, `fae`, etc |
| **Evento S-2500 (Wizard)** | MongoDB | `esocial_events` |
| **Rascunhos S-2500** | MongoDB | `s2500_drafts` |
| **Cache trabalhador** | MongoDB | `s2500_worker_cache` |
| **Cache SERPRO** | MongoDB | `serpro_*_cache` |
| **Empresas (S-2500)** | MongoDB | `companies` |
| **Funcionários (S-2500)** | MongoDB | `employees` |

---

## 🔧 6. MANUTENÇÃO

### Backup SQLite

```powershell
# Copiar arquivo diretamente
Copy-Item "python-backend/s2501.db" "backup/s2501_$(Get-Date -Format 'yyyyMMdd_HHmmss').db"
```

### Backup MongoDB

```powershell
# Usando mongodump
mongodump --db esocial_system --out backup/mongo_$(Get-Date -Format 'yyyyMMdd_HHmmss')
```

### Verificar MongoDB

```powershell
# Via mongosh
mongosh
> use esocial_system
> db.getCollectionNames()
> db.esocial_events.countDocuments()
```

### Verificar SQLite

```powershell
# Via Python
python -c "
import sqlite3
conn = sqlite3.connect('python-backend/s2501.db')
cursor = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\")
for row in cursor: print(row[0])
"
```

---

## 📚 7. ARQUIVOS DE CONFIGURAÇÃO

| Arquivo | Descrição |
|---------|-----------|
| `python-backend/database.py` | Conexão SQLite + SQLAlchemy |
| `python-backend/mongodb_config.py` | Conexão MongoDB (Motor + PyMongo) |
| `python-backend/models.py` | Models SQLAlchemy (~30 tabelas) |
| `database_s2500.py` | Collections MongoDB S-2500 |
| `python-backend/.env` | Variáveis de ambiente |

---

*Documento gerado em 29/01/2026 - Sistema eSocial S-2500/S-2501*
*Revisado e validado contra código fonte real*
