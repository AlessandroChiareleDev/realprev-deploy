# 🗺️ ARQUITETURA COMPLETA DO SISTEMA - SEM DOCKER

**Data:** 2026-01-29  
**Autor:** Copilot  
**Status:** DOCUMENTAÇÃO COMPLETA  
**Sistema:** RealizandoPrev - eSocial S-2500/S-2501

---

## 📋 ÍNDICE

1. [Arquitetura Geral](#-diagrama-1-arquitetura-geral-do-sistema)
2. [Arquitetura Sem Docker](#-diagrama-2-arquitetura-sem-docker-nova)
3. [Fluxo de Dados - Dual Database](#-diagrama-3-fluxo-de-dados---dual-database)
4. [Endpoints da API (93 Rotas)](#-diagrama-4-endpoints-da-api-93-rotas)
5. [Modelo de Dados SQLite](#-diagrama-5-modelo-de-dados-sqlite-s2501db)
6. [Modelo MongoDB](#-diagrama-6-modelo-mongodb-esocial_system)
7. [Fluxo de Inicialização](#-diagrama-7-fluxo-de-inicialização-sem-docker)
8. [Dependências do Sistema](#-diagrama-8-dependências-do-sistema)
9. [Variáveis de Ambiente](#-diagrama-9-variáveis-de-ambiente)
10. [Resumo Executivo](#-resumo-executivo---sistema-sem-docker)

---

## 📊 DIAGRAMA 1: ARQUITETURA GERAL DO SISTEMA

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        SISTEMA eSocial S-2500/S-2501                             │
│                          RealizandoPrev                                          │
└─────────────────────────────────────────────────────────────────────────────────┘
                                      │
          ┌───────────────────────────┼───────────────────────────┐
          │                           │                           │
          ▼                           ▼                           ▼
┌─────────────────────┐   ┌─────────────────────┐   ┌─────────────────────┐
│     FRONTEND        │   │      BACKEND        │   │    DATABASES        │
│     (React)         │   │     (FastAPI)       │   │                     │
│                     │   │                     │   │                     │
│  localhost:3000     │──▶│  localhost:8001     │──▶│ SQLite + MongoDB    │
│                     │   │                     │   │                     │
│  Vite + MUI         │   │  Uvicorn + Python   │   │ :27017 (Mongo)      │
└─────────────────────┘   └─────────────────────┘   └─────────────────────┘
          │                           │                           │
          │                           ▼                           │
          │               ┌─────────────────────┐                 │
          │               │   APIS EXTERNAS     │                 │
          │               │                     │                 │
          │               │  • SERPRO (CPF/CNPJ)│                 │
          │               │  • eSocial Gov.br   │                 │
          │               └─────────────────────┘                 │
          │                                                       │
          └───────────────────────────────────────────────────────┘
```

---

## 📊 DIAGRAMA 2: ARQUITETURA SEM DOCKER (NOVA)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              WINDOWS LOCAL                                       │
│                                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────────┐   │
│  │   FRONTEND       │  │    BACKEND       │  │        DATABASES             │   │
│  │                  │  │                  │  │                              │   │
│  │  📂 frontend/    │  │ 📂 python-backend│  │  ┌─────────────────────────┐ │   │
│  │                  │  │                  │  │  │ 📦 SQLite (s2501.db)    │ │   │
│  │  npm start       │  │  venv/activate   │  │  │                         │ │   │
│  │  :3000           │  │  uvicorn :8001   │  │  │ • Usuários/Login        │ │   │
│  │                  │  │                  │  │  │ • Eventos S-2501        │ │   │
│  │  React 18        │  │  FastAPI         │  │  │ • Cálculos              │ │   │
│  │  Vite            │  │  Python 3.11+    │  │  │ • Certificados          │ │   │
│  │  MUI             │  │                  │  │  │ • Tabelas auxiliares    │ │   │
│  └──────────────────┘  └──────────────────┘  │  └─────────────────────────┘ │   │
│          │                      │            │  ┌─────────────────────────┐ │   │
│          │                      │            │  │ 🍃 MongoDB (localhost)  │ │   │
│          │    HTTP REST API     │            │  │ :27017                  │ │   │
│          └──────────────────────┘            │  │                         │ │   │
│                      │                       │  │ • Empresas (companies)  │ │   │
│                      │                       │  │ • Funcionários          │ │   │
│                      ▼                       │  │ • Drafts S-2500         │ │   │
│          ┌──────────────────┐                │  │ • Cache SERPRO          │ │   │
│          │  .env (Config)   │                │  └─────────────────────────┘ │   │
│          │                  │                │                              │   │
│          │ MONGODB_URL      │                └──────────────────────────────┘   │
│          │ JWT_SECRET       │                                                   │
│          │ SERPRO_KEYS      │                                                   │
│          └──────────────────┘                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 DIAGRAMA 3: FLUXO DE DADOS - DUAL DATABASE

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         BACKEND (FastAPI) - DUAL DATABASE                        │
└─────────────────────────────────────────────────────────────────────────────────┘
                                      │
          ┌───────────────────────────┴───────────────────────────┐
          │                                                       │
          ▼                                                       ▼
┌─────────────────────────────────┐         ┌─────────────────────────────────────┐
│   SQLite (s2501.db)             │         │   MongoDB (esocial_system)          │
│   database.py + models.py       │         │   mongodb_config.py                 │
│                                 │         │                                     │
│  📋 TABELAS PRINCIPAIS:         │         │  📋 COLLECTIONS:                    │
│                                 │         │                                     │
│  👤 AUTENTICAÇÃO:               │         │  🏢 CADASTROS:                      │
│  ├─ users                       │         │  ├─ companies (empresas)            │
│  └─ user_logs                   │         │  ├─ employees (funcionários)        │
│                                 │         │  └─ processes (processos judiciais) │
│  📄 EVENTOS S-2501:             │         │                                     │
│  ├─ evt_cont_procs              │         │  📝 DRAFTS S-2500:                  │
│  ├─ ide_trabs                   │         │  ├─ s2500_drafts                    │
│  ├─ calc_tribs                  │         │  └─ s2500_worker_cache              │
│  ├─ info_crirfs                 │         │                                     │
│  ├─ info_irs                    │         │  📦 CACHE:                          │
│  ├─ info_rras                   │         │  ├─ certified_companies (SERPRO)    │
│  └─ ...                         │         │  └─ audit_logs                      │
│                                 │         │                                     │
│  💰 CÁLCULOS:                   │         │  🔐 AUTH (backup):                  │
│  ├─ ResultCalc                  │         │  └─ users (opcional)                │
│  ├─ parcelamento                │         │                                     │
│  └─ info_cr_contribs            │         │                                     │
│                                 │         │                                     │
│  📜 CERTIFICADOS:               │         │                                     │
│  └─ certificados                │         │                                     │
│                                 │         │                                     │
│  📊 TABELAS AUXILIARES:         │         │                                     │
│  ├─ cnae                        │         │                                     │
│  ├─ fpas                        │         │                                     │
│  ├─ gilrat                      │         │                                     │
│  ├─ fae                         │         │                                     │
│  ├─ tabCRPrev                   │         │                                     │
│  └─ tipo_depen                  │         │                                     │
│                                 │         │                                     │
│  📤 REPOSITÓRIO eSocial:        │         │                                     │
│  ├─ repos_web_service           │         │                                     │
│  ├─ retorno_s5501               │         │                                     │
│  └─ retorno_s5501_tributos      │         │                                     │
└─────────────────────────────────┘         └─────────────────────────────────────┘
```

---

## 📊 DIAGRAMA 4: ENDPOINTS DA API (93 ROTAS)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         API ENDPOINTS - FastAPI                                  │
│                         http://localhost:8001                                    │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 🔐 AUTENTICAÇÃO & USUÁRIOS

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/token` | Login (gera JWT) |
| POST | `/register` | Registrar usuário |
| POST | `/users` | Criar usuário (admin) |
| GET | `/users/me` | Dados do usuário logado |
| GET | `/users/` | Listar usuários |
| PUT | `/users/{id}` | Atualizar usuário |
| PUT | `/users/me/password` | Alterar senha |
| DELETE | `/users/{id}` | Remover usuário |

### 🏢 EMPRESAS (SQLite ide_empregadors)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/companies` | Listar empresas do usuário |
| POST | `/api/companies` | Criar empresa |
| GET | `/api/companies/{id}` | Detalhes empresa |
| PUT | `/api/companies/{id}` | Atualizar empresa |
| DELETE | `/api/companies/{id}` | Remover empresa |
| POST | `/api/companies/from-serpro/{cnpj}` | Criar empresa via SERPRO |

### 👥 FUNCIONÁRIOS (SQLite ide_trabs)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/employees` | Listar funcionários |
| POST | `/api/employees` | Criar funcionário |
| GET | `/api/employees/{id}` | Detalhes funcionário |
| PUT | `/api/employees/{id}` | Atualizar funcionário |
| DELETE | `/api/employees/{id}` | Remover funcionário |
| GET | `/api/workers` | Listar trabalhadores (legacy) |
| GET | `/workers/` | Trabalhadores por empresa |

### 📝 S-2500 DRAFTS (MongoDB s2500_drafts)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/s2500/drafts` | Listar rascunhos |
| POST | `/api/s2500/draft` | Criar/atualizar rascunho |
| GET | `/api/s2500/draft/{id}` | Detalhes rascunho |
| DELETE | `/api/s2500/draft/{id}` | Remover rascunho |
| POST | `/api/s2500/reset-status/{id}` | Resetar status |
| POST | `/api/s2500/sign/{id}` | Assinar XML |
| POST | `/api/s2500/send/{id}` | Enviar ao eSocial |
| GET | `/api/s2500/consultar/{id}` | Consultar protocolo |
| GET | `/api/s2500/cache/{cpf}` | Cache do trabalhador |
| GET | `/api/s2500/cache` | Listar cache |
| DELETE | `/api/s2500/cache/{cpf}` | Limpar cache |

### 📄 S-2501 EVENTOS (SQLite evt_cont_procs)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/evtcontproc/` | Criar evento |
| GET | `/evtcontproc/{cpf}` | Detalhes por CPF |
| PUT | `/ideevento/{cpf}` | Atualizar identificação |
| POST | `/api/esocial/s2501/generate` | Gerar XML S-2501 |
| POST | `/api/esocial/s3500/generate` | Gerar XML S-3500 (exclusão) |
| POST | `/api/esocial/s2555/generate` | Gerar XML S-2555 |

### 💰 CÁLCULOS

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/calculate-preview/{cpf}` | Preview de cálculo |
| POST | `/calculate-preview-export/{cpf}` | Export preview |
| POST | `/calculate/{cpf}` | Executar cálculo |
| DELETE | `/calculation/{cpf}` | Remover cálculo |
| POST | `/api/parcelamento/calcular` | Calcular parcelamento IRRF |
| POST | `/api/parcelamento/calcular-preview` | Preview parcelamento |
| POST | `/api/parcelamento/salvar` | Salvar parcelamento |
| GET | `/api/parcelamento/{cpf}/detalhes` | Detalhes parcelamento |
| DELETE | `/api/parcelamento/{cpf}` | Remover parcelamento |

### 🔗 SERPRO APIs

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/serpro/cpf/{cpf}` | Consultar CPF |
| GET | `/api/serpro/cnpj/{cnpj}` | Consultar CNPJ |
| GET | `/api/serpro/simples/{cnpj}` | Consultar Simples Nacional |
| GET | `/api/serpro/caepf/{cpf}` | Consultar CAEPF |

### 📜 CERTIFICADOS DIGITAIS

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/certificado/upload` | Upload certificado .pfx |
| GET | `/api/certificado/ativo` | Certificado ativo |
| DELETE | `/api/certificado/{id}` | Remover certificado |

### 📤 eSocial ENVIO/CONSULTA

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/esocial/assinar/{id}` | Assinar XML |
| GET | `/api/esocial/verificar-assinatura/{id}` | Verificar assinatura |
| POST | `/api/esocial/enviar/{id}` | Enviar evento |
| GET | `/api/esocial/consultar/{id}` | Consultar retorno |
| GET | `/api/esocial/retorno/{id}` | Dados do retorno |
| GET | `/api/esocial/retorno/download/{id}` | Download XML retorno |
| GET | `/api/esocial/download/{id}` | Download XML evento |
| GET | `/api/esocial/preview/{id}` | Preview XML |

### 📊 S-5501 (RETORNO AUTOMÁTICO)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/esocial/s5501/processar/{id}` | Processar retorno |
| POST | `/api/esocial/s5501/baixar-automatico/{id}` | Baixar automático |
| GET | `/api/esocial/s5501/scheduler/status` | Status do scheduler |
| GET | `/api/esocial/s5501/scheduler/logs` | Logs do scheduler |
| GET | `/api/esocial/s5501/scheduler/log-tecnico` | Log técnico |
| GET | `/api/esocial/s5501/visualizar/{id}` | Visualizar S-5501 |
| GET | `/api/esocial/s5501/download/{id}` | Download S-5501 |

### 📋 TABELAS AUXILIARES

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/tabcrprev/` | Tabela CR Previdenciário |
| GET | `/tipodepen/` | Tipos de dependentes |
| GET | `/api/fae/` | Tabela FAE (acidentes) |
| GET | `/tabelas/cnae/` | Tabela CNAE |
| GET | `/tabelas/cnae/opcoes/{cod}` | Opções CNAE |
| GET | `/tabelas/cnae/historico/{cod}` | Histórico CNAE |
| POST | `/tabelas/cnae/` | Criar CNAE |
| PUT | `/tabelas/cnae/{cod}/{fpas}/{terc}` | Atualizar CNAE |
| GET | `/tabelas/fpas/` | Tabela FPAS |
| GET | `/tabelas/fpas/historico/{id}` | Histórico FPAS |
| POST | `/tabelas/fpas/` | Criar FPAS |
| PUT | `/tabelas/fpas/{id}` | Atualizar FPAS |

### 🔧 SISTEMA

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/status` | Status do sistema |
| GET | `/api/config/ambiente` | Configuração ambiente eSocial |
| GET | `/user-logs/` | Logs do usuário |
| DELETE | `/user-logs/` | Limpar logs |
| POST | `/user-logs/manual-entry` | Adicionar log manual |
| GET | `/api/processes` | Listar processos |
| GET | `/api/processes/cpf/{cpf}` | Processos por CPF |

---

## 📊 DIAGRAMA 5: MODELO DE DADOS SQLite (s2501.db)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         SQLite - s2501.db                                        │
│                         Modelo de Dados Completo                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│     users       │      │  ide_empregadors│◄────▶│      fae        │
├─────────────────┤      ├─────────────────┤      ├─────────────────┤
│ id PK           │      │ id PK           │      │ id PK           │
│ username        │◄────▶│ user_id FK      │      │ aliquota        │
│ hashed_password │      │ tplnsc          │      │ descricao       │
│ role (enum)     │      │ nrinsc (CNPJ)   │      └─────────────────┘
│ disabled        │      │ razao_social    │
│ force_password  │      │ nome_fantasia   │
└─────────────────┘      │ codCNAE         │
        │                │ fae_id FK       │
        ▼                │ coop, ccp, agro │
┌─────────────────┐      │ optante_simples │
│   user_logs     │      └─────────────────┘
├─────────────────┤              │
│ id PK           │              │ (1:N)
│ username        │              ▼
│ timestamp       │      ┌─────────────────┐      ┌─────────────────┐
│ action          │      │   ide_trabs     │      │  tipo_depen     │
│ description     │      ├─────────────────┤      ├─────────────────┤
│ is_permanent    │      │ id PK           │      │ id PK           │
└─────────────────┘      │ cpfTrab         │      │ codigo          │
                         │ company_id FK   │      │ descricao       │
                         │ user_id FK      │      └─────────────────┘
                         │ data_nascimento │              │
                         │ tem_caepf       │              │
                         │ evt_cont_proc_id│              ▼
                         └─────────────────┘      ┌─────────────────┐
                                 │                │   info_deps     │
                    ┌────────────┼────────────┐   ├─────────────────┤
                    │            │            │   │ cpfDep          │
                    ▼            ▼            ▼   │ nome            │
         ┌─────────────┐ ┌─────────────┐ ┌───────│ tpDep FK        │
         │ calc_tribs  │ │info_crirfs  │ │Result │ depIRRF         │
         ├─────────────┤ ├─────────────┤ │Calc   └─────────────────┘
         │ id PK       │ │ id PK       │ ├───────────────┤
         │ perRef      │ │ tpCR        │ │ cpf PK        │
         │ vrBcCpMensal│ │ vrCR        │ │ proceso PK    │
         │ vrBcCp13    │ │ vrCR13      │ │ periodo PK    │
         │ vrinss      │ │ ide_trab_id │ │ basecal       │
         │ ide_trab_id │ └─────────────┘ │ insscal       │
         └─────────────┘         │        │ gilrat        │
                 │               │        │ contribpatron │
                 ▼               ▼        └───────────────┘
         ┌─────────────┐ ┌─────────────┐
         │info_cr_     │ │ info_irs    │
         │contribs     │ ├─────────────┤
         ├─────────────┤ │ vrRendTrib  │
         │ tpCR        │ │ vrJurosMora │
         │ vrCR        │ │ vrPrevOfic  │
         │ calc_trib_id│ └─────────────┘
         └─────────────┘
```

### Tabelas Auxiliares

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│      cnae       │  │      fpas       │  │     gilrat      │  │   tabCRPrev     │
├─────────────────┤  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤
│ id PK           │  │ id PK           │  │ codtp PK        │  │ id PK           │
│ codcnae         │  │ codfpas         │  │ tpempresa       │  │ tpCRcod         │
│ codfpas FK      │  │ tipo_contribuic │  │ codreceita      │  │ descricaoCR     │
│ rat             │  │ percentual      │  └─────────────────┘  └─────────────────┘
│ cod_terc        │  │ cod_receita     │
│ dtinicio        │  │ cod_terc        │
│ dtfim           │  │ coop, ccp, agro │
└─────────────────┘  └─────────────────┘
```

### Repositório eSocial

```
┌───────────────────┐     ┌───────────────────┐     ┌───────────────────┐
│ repos_web_service │────▶│  retorno_s5501    │────▶│ retorno_s5501_    │
├───────────────────┤     ├───────────────────┤     │ tributos          │
│ id PK             │     │ id PK             │     ├───────────────────┤
│ cnpjEmpr          │     │ repos_webservice_id│    │ id PK             │
│ cpfTrab           │     │ nr_rec_arq_base   │     │ retorno_s5501_id  │
│ processo          │     │ nr_proc_trab      │     │ per_ref           │
│ tipo (E/R/D)      │     │ total_periodos    │     └───────────────────┘
│ protocolo         │     │ valor_total_geral │              │
│ status (S/R)      │     │ xml_path          │              ▼
│ xml_path          │     └───────────────────┘     ┌───────────────────┐
│ evento_id         │                               │ retorno_s5501_    │
└───────────────────┘                               │ contrib           │
                                                    ├───────────────────┤
┌─────────────────┐                                 │ tp_cr             │
│  certificados   │                                 │ vr_cr             │
├─────────────────┤                                 └───────────────────┘
│ id PK           │
│ cnpj            │
│ nome_titular    │
│ arquivo_path    │
│ senha_encrypted │
│ validade        │
│ ativo           │
└─────────────────┘
```

---

## 📊 DIAGRAMA 6: MODELO MongoDB (esocial_system)

### Collection: s2500_drafts

```javascript
{
  _id: ObjectId,
  username: String,           // Usuário que criou
  status: String,             // draft, sent, processed, error
  formData: {
    // Step 1 - Evento
    indRetif: Number,         // 1=original, 2=retificação
    tpAmb: Number,            // 1=produção, 2=homologação
    procEmi: Number,          // Processo emissor
    verProc: String,          // Versão do processo

    // Step 2 - Empregador
    tpInsc: Number,           // 1=CNPJ, 2=CPF
    nrInsc: String,           // Número inscrição

    // Step 3 - Processo
    origem: Number,           // 1=judicial, 2=TAC, 3=decisão admin
    nrProcTrab: String,       // Número do processo
    tpTrib: Number,           // Tipo de tributo
    codVara: String,          // Código da vara
    dtSentenca: String,       // Data da sentença

    // Step 4 - Trabalhador
    cpfTrab: String,          // CPF do trabalhador
    nmTrab: String,           // Nome do trabalhador
    dtNascto: String,         // Data de nascimento

    // Step 5 - Contrato (COMPLEXO)
    tpContr: Number,          // Tipo de contrato
    indContr: String,         // S/N - reconhecimento vínculo
    matricula: String,        // Matrícula
    codCateg: Number,         // Código categoria
    tpRegTrab: Number,        // Regime trabalhista
    tpRegPrev: Number,        // Regime previdenciário
    dtAdm: String,            // Data admissão
    dtDeslig: String,         // Data desligamento
    // ...

    // Step 8 - XML Gerado
    xmlGerado: String         // XML S-2500 completo
  },
  createdAt: Date,
  updatedAt: Date
}
```

### Collection: s2500_worker_cache

```javascript
{
  _id: ObjectId,
  cpf: String,                // CPF do trabalhador (índice)
  company_id: String,         // ID da empresa (índice)
  nrProcTrab: String,         // Número do processo
  workerData: {               // Dados do trabalhador do S-2500
    nmTrab: String,
    dtNascto: String,
    codCateg: Number,
    // ...
  },
  expires_at: Date            // TTL 90 dias
}
```

### Collection: certified_companies

```javascript
{
  _id: ObjectId,
  cnpj: String,               // CNPJ (único)
  data: {                     // Dados do SERPRO
    razaoSocial: String,
    nomeFantasia: String,
    naturezaJuridica: String,
    cnae: String,
    // ...
  },
  cached_at: Date             // TTL 90 dias
}
```

### Collection: esocial_events

```javascript
{
  _id: ObjectId,
  event_id: String,           // ID do evento (único)
  ideTrab: { cpfTrab, ... },  // Dados do trabalhador
  ideEmpregador: { nrInsc },  // Dados do empregador
  infoProcesso: { nrProcTrab },// Dados do processo
  status: String,             // sent, processed, error
  created_at: Date
}
```

---

## 📊 DIAGRAMA 7: FLUXO DE INICIALIZAÇÃO SEM DOCKER

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                     INICIALIZAÇÃO LOCAL (SEM DOCKER)                             │
└─────────────────────────────────────────────────────────────────────────────────┘

     ┌─────────────────────────────────────────────────────────────────────┐
     │                    .\start-dev.ps1                                   │
     └─────────────────────────────────────────────────────────────────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         │                          │                          │
         ▼                          ▼                          ▼
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│ 1. MONGODB      │      │ 2. BACKEND      │      │ 3. FRONTEND     │
│                 │      │                 │      │                 │
│ Get-Service     │      │ cd python-      │      │ cd frontend     │
│ MongoDB         │      │ backend         │      │                 │
│                 │      │                 │      │ npm start       │
│ Se parado:      │      │ .\venv\Scripts\ │      │                 │
│ Start-Service   │      │ Activate.ps1    │      │ :3000           │
│ MongoDB         │      │                 │      │                 │
│                 │      │ uvicorn main:app│      │                 │
│ :27017          │      │ --port 8001     │      │                 │
│                 │      │ --reload        │      │                 │
└─────────────────┘      └─────────────────┘      └─────────────────┘
         │                          │                          │
         │                          │                          │
         └──────────────────────────┼──────────────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────┐
                    │     SISTEMA PRONTO        │
                    │                           │
                    │ Frontend: localhost:3000  │
                    │ Backend:  localhost:8001  │
                    │ MongoDB:  localhost:27017 │
                    │ Swagger:  localhost:8001  │
                    │           /docs           │
                    └───────────────────────────┘
```

---

## 📊 DIAGRAMA 8: DEPENDÊNCIAS DO SISTEMA

### Backend (python-backend/requirements.txt)

| Categoria | Pacotes |
|-----------|---------|
| 🌐 **Web Framework** | fastapi, uvicorn[standard], python-multipart |
| 📦 **Databases** | sqlalchemy (SQLite ORM), pymongo (MongoDB sync), motor (MongoDB async) |
| 🔐 **Autenticação** | python-jose[cryptography], passlib[bcrypt], bcrypt |
| 📜 **Certificados** | cryptography, signxml, pyOpenSSL |
| 🌍 **HTTP/APIs** | requests, httpx, lxml |
| 📊 **Utilitários** | python-dotenv, pytz, schedule (scheduler) |

### Frontend (frontend/package.json)

| Categoria | Pacotes |
|-----------|---------|
| ⚛️ **React** | react ^18, react-dom, react-router-dom |
| 🎨 **UI/MUI** | @mui/material, @mui/icons-material, @mui/x-date-pickers, @emotion/react |
| 🔧 **Build** | vite, @vitejs/plugin-react |
| 📦 **Utilitários** | axios, date-fns, react-input-mask |

### Testes E2E (e2e-tests/package.json)

| Categoria | Pacotes |
|-----------|---------|
| 🧪 **Testing** | @playwright/test |

---

## 📊 DIAGRAMA 9: VARIÁVEIS DE AMBIENTE

Arquivo: `python-backend/.env`

```env
# ============================================
# 🗄️ MONGODB
# ============================================
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=esocial_system

# ============================================
# 🔐 JWT/SEGURANÇA
# ============================================
JWT_SECRET=your_jwt_secret_key_here_min_32_characters_change_in_production

# ============================================
# 🔗 SERPRO
# ============================================
SERPRO_CNPJ_ENVIRONMENT=production
SERPRO_CPF_ENVIRONMENT=production
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
SERPRO_CPF_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CPF_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a

# ============================================
# ⚙️ AMBIENTE eSocial
# ============================================
# Opções: homologacao | producao_restrita | producao
ESOCIAL_AMBIENTE=producao_restrita

# ============================================
# 🐍 PYTHON
# ============================================
PYTHONUNBUFFERED=1
```

---

## 📋 RESUMO EXECUTIVO - SISTEMA SEM DOCKER

### Componentes Principais

| Componente | Localização | Porta | Comando |
|------------|-------------|-------|---------|
| **Frontend** | `frontend/` | 3000 | `npm start` |
| **Backend** | `python-backend/` | 8001 | `uvicorn main:app --port 8001 --reload` |
| **MongoDB** | Serviço Windows | 27017 | `Get-Service MongoDB` |
| **SQLite** | `python-backend/s2501.db` | - | (arquivo local) |

### Distribuição de Dados por Banco

| Banco | Dados Armazenados |
|-------|-------------------|
| **SQLite** | Usuários, Eventos S-2501, Cálculos, Certificados, Tabelas auxiliares, Repositório eSocial |
| **MongoDB** | Empresas, Funcionários, Drafts S-2500, Cache SERPRO, Processos, Logs de auditoria |

### Estatísticas

| Métrica | Valor |
|---------|-------|
| Total de Endpoints | 93 rotas |
| Total de Tabelas SQLite | ~30 |
| Total de Collections MongoDB | ~8 |

---

## 🚀 COMANDOS RÁPIDOS

### Iniciar Sistema Local

```powershell
# 1. Verificar/Iniciar MongoDB
Get-Service MongoDB
Start-Service MongoDB  # Se necessário

# 2. Iniciar Backend
cd python-backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# 3. Iniciar Frontend (outro terminal)
cd frontend
npm start
```

### Verificar Status

```powershell
# MongoDB
mongosh --eval "db.runCommand({ping:1})"

# Backend
curl http://localhost:8001/status

# Frontend
curl http://localhost:3000
```

---

## 📚 REFERÊNCIAS

| Documento | Descrição |
|-----------|-----------|
| [MIGRACAO_SEM_DOCKER.md](../MIGRACAO_SEM_DOCKER.md) | Guia de migração passo a passo |
| [PROBLEMAS_MIGRACAO_DOCKER.md](../PROBLEMAS_MIGRACAO_DOCKER.md) | Troubleshooting de problemas |
| [DOCKER_README.md](../DOCKER_README.md) | Documentação Docker (referência) |
| [docker-compose.yml](../docker-compose.yml) | Configuração Docker original |

---

*Documentação gerada em 2026-01-29 | Sistema RealizandoPrev - eSocial S-2500/S-2501*
