# 🏗️ Arquitetura do Sistema eSocial S-2500/S-2501 (SEM DOCKER)

> **Versão**: 2.1.0 - Ambiente Local Windows  
> **Data de Migração**: 29/01/2026  
> **Última Atualização**: 29/01/2026 - Testes E2E corrigidos  
> **Status**: ✅ Migrado com sucesso do Docker para ambiente local

---

## 📋 Sumário

1. [Visão Geral do Sistema](#1-visão-geral-do-sistema)
2. [🚀 GUIA RÁPIDO - Instalação Nova Máquina](#2-guia-rápido---instalação-nova-máquina)
3. [Ambiente Local vs Docker](#3-ambiente-local-vs-docker)
4. [Stack Tecnológico](#4-stack-tecnológico)
5. [Arquitetura de Componentes](#5-arquitetura-de-componentes)
6. [Configuração do Ambiente](#6-configuração-do-ambiente)
7. [Comandos de Inicialização](#7-comandos-de-inicialização)
8. [Estrutura de Dados](#8-estrutura-de-dados)
9. [Integração com SERPRO](#9-integração-com-serpro)
10. [Testes E2E com Playwright](#10-testes-e2e-com-playwright)
11. [Troubleshooting](#11-troubleshooting)

---

## 1. Visão Geral do Sistema

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    SISTEMA eSocial S-2500/S-2501                            │
│                     (AMBIENTE LOCAL WINDOWS)                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    HTTP    ┌─────────────────┐    HTTPS   ┌─────────┐ │
│  │   React App     │ ◄────────► │   FastAPI       │ ◄────────► │ SERPRO  │ │
│  │   Port: 3000    │            │   Port: 8001    │            │  API    │ │
│  └────────┬────────┘            └────────┬────────┘            └─────────┘ │
│           │                              │                                  │
│           │                              ▼                                  │
│           │                    ┌─────────────────────┐                     │
│           │                    │    DUAL DATABASE    │                     │
│           │                    ├──────────┬──────────┤                     │
│           │                    │ MongoDB  │ SQLite   │                     │
│           │                    │ S-2500   │ S-2501   │                     │
│           │                    │ Port:    │ File:    │                     │
│           │                    │ 27017    │ s2501.db │                     │
│           │                    └──────────┴──────────┘                     │
│           │                                                                 │
│           └────────────── Navegador do Usuário ─────────────────           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🚀 GUIA RÁPIDO - Instalação Nova Máquina

### 📦 O QUE INSTALAR (Lobo e novos devs)

Execute estes comandos no **PowerShell como Administrador**:

```powershell
# 1️⃣ MONGODB 8.x (Banco de Dados)
winget install MongoDB.Server

# 2️⃣ PYTHON 3.11+ (Backend)
winget install Python.Python.3.11

# 3️⃣ NODE.JS LTS (Frontend)
winget install OpenJS.NodeJS.LTS

# 4️⃣ MONGOSH (Shell MongoDB - Opcional mas recomendado)
winget install MongoDB.Shell
```

### ⏱️ Tempo estimado: 10-15 minutos

### ✅ Checklist pós-instalação

| Software | Verificar | Comando |
|----------|-----------|---------|
| MongoDB | Serviço rodando | `Get-Service MongoDB` |
| Python | Versão 3.11+ | `python --version` |
| Node.js | Versão 18+ | `node --version` |
| npm | Disponível | `npm --version` |

---

### 🔧 CONFIGURAÇÃO INICIAL (Primeira vez)

```powershell
# 1️⃣ Clonar o projeto
git clone <URL_DO_REPOSITORIO>
cd Projeto

# 2️⃣ Configurar Backend Python
cd python-backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3️⃣ Configurar arquivo .env
# Copiar .env.example para .env e editar com suas credenciais
Copy-Item .env.example .env

# 4️⃣ Configurar Frontend
cd ..\frontend
npm install

# 5️⃣ Configurar Testes E2E (opcional)
cd ..\e2e-tests
npm install
npx playwright install chromium
```

---

### 🏃 INICIAR O SISTEMA (Uso Diário)

```powershell
# Terminal 1 - Backend
cd python-backend
.\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# Terminal 2 - Frontend
cd frontend
npm start
```

**URLs do Sistema:**
- 🖥️ Frontend: http://localhost:3000
- 🔌 Backend API: http://localhost:8001
- 📚 Swagger: http://localhost:8001/docs
- 🔐 Login: Xande / 1234

---

## 3. Ambiente Local vs Docker

### Comparativo

| Aspecto | Docker (Antes) | Local (Agora) |
|---------|---------------|---------------|
| **MongoDB** | Container `mongo:7.0` | Windows Service `MongoDB 8.2.4` |
| **Python** | Dockerfile | Python 3.11.9 + venv |
| **Node.js** | N/A (build direto) | Node.js LTS |
| **Startup** | `docker-compose up` | Scripts PowerShell |
| **Dados** | Volume Docker | Diretório local |
| **Backup** | `docker exec` | `mongodump` local |
| **Performance** | Virtualizado | Nativo |

### Vantagens da Migração

✅ **Performance nativa** - Sem overhead de containerização  
✅ **Debug facilitado** - Acesso direto aos logs e processos  
✅ **Menor consumo de RAM** - Sem Docker Desktop  
✅ **Startup mais rápido** - Serviços já em execução  
✅ **Integração IDE** - VS Code conecta diretamente  

---

## 3. Stack Tecnológico

> 📚 **Documentação Completa de Bancos:** [docs/ARQUITETURA_BANCOS_DADOS.md](../docs/ARQUITETURA_BANCOS_DADOS.md)

```
┌───────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                   │
├───────────────────────────────────────────────────────────────────┤
│  React 18.x          │  Create React App                         │
│  Material-UI 5.x     │  Componentes de interface                 │
│  Axios               │  Cliente HTTP                             │
│  React Router        │  Navegação SPA                            │
└───────────────────────────────────────────────────────────────────┘
                              ▼
┌───────────────────────────────────────────────────────────────────┐
│                        BACKEND                                    │
├───────────────────────────────────────────────────────────────────┤
│  FastAPI 0.109.x     │  Framework API REST                       │
│  Python 3.11.9       │  Runtime via venv local                   │
│  Uvicorn             │  ASGI Server                              │
│  Motor               │  MongoDB async driver (S-2500)            │
│  SQLAlchemy          │  ORM para SQLite (S-2501)                 │
│  APScheduler         │  Tarefas agendadas (S-5501)               │
│  Passlib + JWT       │  Autenticação                             │
└───────────────────────────────────────────────────────────────────┘
                              ▼
┌───────────────────────────────────────────────────────────────────┐
│                      DATABASES                                    │
├───────────────────────────────────────────────────────────────────┤
│  MongoDB 8.2.4       │  Sistema S-2500 (Wizard 8 Steps)          │
│  (Windows Service)   │  Cache SERPRO (CPF, CNPJ, Simples, CAEPF) │
│  porta: 27017        │  Empresas/Funcionários (contexto S-2500)  │
├───────────────────────────────────────────────────────────────────┤
│  SQLite              │  Sistema S-2501 COMPLETO (13 Abas)        │
│  (Arquivo local)     │  Autenticação (users, login, permissões)  │
│  s2501.db            │  Cálculos, Certificados, Retornos S-5501  │
│                      │  Tabelas auxiliares (CNAE, FPAS, FAE...)  │
└───────────────────────────────────────────────────────────────────┘
```

---

## 4. Arquitetura de Componentes

### 4.1 Frontend React (Port 3000)

```
frontend/
├── public/
├── src/
│   ├── components/
│   │   ├── wizard/         # Wizard S-2500 (8 steps)
│   │   │   ├── Step1EventInfo.jsx
│   │   │   ├── Step2EmployerInfo.jsx
│   │   │   ├── Step3ProcessInfo.jsx
│   │   │   ├── Step4WorkerInfo.jsx
│   │   │   ├── Step5ContractInfo.jsx  # ⭐ Mais complexo
│   │   │   ├── Step6ReviewValidation.jsx
│   │   │   ├── Step7ReviewValidation.jsx
│   │   │   └── Step8XMLGeneration.jsx
│   │   └── ...
│   ├── services/
│   │   └── api.js          # Axios configurado
│   └── App.js
└── package.json
```

### 4.2 Backend FastAPI (Port 8001)

```
python-backend/
├── main.py                 # Entrada FastAPI
├── mongodb_config.py       # Conexão MongoDB
├── database.py             # SQLite + SQLAlchemy
├── models.py               # Modelos Pydantic/SQLAlchemy
├── config.py               # Variáveis de ambiente
├── serpro_service.py       # Integração SERPRO
├── s5501_scheduler.py      # Scheduler automático
├── requirements.txt        # Dependências Python
├── .env                    # Configurações locais
├── s2501.db               # Banco SQLite
└── venv/                   # Ambiente virtual Python
```

### 4.3 Banco de Dados MongoDB (Sistema S-2500)

```
esocial_system/              # Database principal
├── esocial_events          # Eventos S-2500 enviados
├── s2500_drafts            # Rascunhos S-2500 (Wizard 8 Steps)
├── s2500_worker_cache      # Cache trabalhador S-2500 → S-2501 (TTL: 90 dias)
├── companies               # Empresas (contexto S-2500)
├── employees               # Funcionários (contexto S-2500)
├── employee_registrations  # Registros simplificados
├── employer_registrations  # Registros simplificados
├── certified_companies     # Cache empresas SERPRO (TTL: 90 dias)
├── serpro_cache            # Cache geral SERPRO
├── serpro_cpf_cache        # Cache consultas CPF
├── serpro_caepf_cache      # Cache consultas CAEPF
├── serpro_simples_cache    # Cache Simples Nacional
├── users                   # Usuários (fallback do SQLite)
├── audit_logs              # Logs de auditoria
└── api_credentials         # Credenciais de API
```

### 4.4 Banco de Dados SQLite (Sistema S-2501)

```
s2501.db                    # Arquivo SQLite (~30 tabelas)
├── AUTENTICAÇÃO
│   ├── users               # Usuários (Lobo, Xande, etc)
│   └── user_logs           # Logs de auditoria
├── EVENTO S-2501 (13 ABAS)
│   ├── ide_empregadors     # Aba 1: Empregador
│   ├── evt_cont_procs      # Aba 2: Processo
│   ├── ide_trabs           # Aba 3: Trabalhador
│   ├── calc_tribs          # Aba 4: Cálculos
│   ├── info_crirfs         # Aba 5: IR
│   ├── info_rras           # Aba 6: RRA
│   ├── rend_isen0561s      # Aba 7: Rendimentos Isentos
│   ├── ded_depens          # Aba 8: Deduções
│   ├── pen_alims           # Aba 9: Pensão Alimentícia
│   ├── info_proc_rets      # Aba 10: Proc. Não Retenção
│   ├── info_ir_complems    # Aba 11: Dependentes
│   ├── certificados        # Aba 12: Certificado Digital
│   └── repos_web_service   # Aba 13: Repositório WebService
├── CÁLCULOS
│   ├── ResultCalc          # Resultado cálculo automático
│   └── parcelamento        # Parcelamento tributos/IRRF
├── RETORNO S-5501
│   ├── retorno_s5501       # Retorno eSocial
│   ├── retorno_s5501_tributos
│   ├── retorno_s5501_contrib
│   └── retorno_s5501_irrf
└── TABELAS AUXILIARES
    ├── cnae                # CNAE → FPAS
    ├── fpas                # Alíquotas
    ├── gilrat              # Graus de risco
    ├── fae                 # Fator Acidentário
    ├── tipo_depen          # Tipos de dependentes
    └── tabCRPrev           # Códigos de receita (Tab 29)
```

---

## 5. Configuração do Ambiente

### 5.1 Arquivo .env (python-backend/.env)

```env
# MongoDB Local
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=esocial_system

# JWT Authentication
JWT_SECRET=sua_chave_secreta_aqui
JWT_ALGORITHM=HS256

# SERPRO API
SERPRO_CPF_URL=https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v1/cpf/
SERPRO_CNPJ_URL=https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v1/cnpj/
SERPRO_AUTH_URL=https://gateway.apiserpro.serpro.gov.br/oauth2/jwt-token
SERPRO_CONSUMER_KEY=sua_consumer_key
SERPRO_CONSUMER_SECRET=sua_consumer_secret

# Ambiente
ENVIRONMENT=development
DEBUG=true
```

### 5.2 Serviços Windows

| Serviço | Status | Porta | Comando |
|---------|--------|-------|---------|
| MongoDB | Auto | 27017 | `net start MongoDB` |
| Backend | Manual | 8001 | `uvicorn main:app` |
| Frontend | Manual | 3000 | `npm start` |

---

## 6. Comandos de Inicialização

### 6.1 Iniciar Sistema Completo

```powershell
# Terminal 1 - Backend
cd C:\Users\NITRO\Documents\GitHub\Projeto\python-backend
.\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# Terminal 2 - Frontend
cd C:\Users\NITRO\Documents\GitHub\Projeto\frontend
& "C:\Program Files\nodejs\npm.cmd" start
```

### 6.2 Verificar MongoDB

```powershell
# Verificar serviço
Get-Service MongoDB

# Conectar via shell
& "C:\Users\NITRO\AppData\Local\Programs\mongosh\mongosh.exe" mongodb://localhost:27017/esocial_system

# Listar coleções
mongosh --eval "use esocial_system; db.getCollectionNames()"
```

### 6.3 Verificar Backend

```powershell
# Status da API
Invoke-RestMethod -Uri "http://localhost:8001/status"

# Documentação Swagger
Start-Process "http://localhost:8001/docs"
```

### 6.4 Script de Inicialização (start-local.ps1)

```powershell
# Arquivo: start-local.ps1
Write-Host "🚀 Iniciando Sistema eSocial Local..." -ForegroundColor Cyan

# Verificar MongoDB
if ((Get-Service MongoDB).Status -ne 'Running') {
    Write-Host "⏳ Iniciando MongoDB..." -ForegroundColor Yellow
    Start-Service MongoDB
}
Write-Host "✅ MongoDB rodando" -ForegroundColor Green

# Iniciar Backend
Write-Host "⏳ Iniciando Backend FastAPI..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd 'C:\Users\NITRO\Documents\GitHub\Projeto\python-backend'; .\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

Start-Sleep -Seconds 3

# Iniciar Frontend
Write-Host "⏳ Iniciando Frontend React..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd 'C:\Users\NITRO\Documents\GitHub\Projeto\frontend'; & 'C:\Program Files\nodejs\npm.cmd' start"

Write-Host ""
Write-Host "🎉 Sistema eSocial iniciado!" -ForegroundColor Green
Write-Host "   Backend:  http://localhost:8001" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "   Swagger:  http://localhost:8001/docs" -ForegroundColor Cyan
```

---

## 7. Estrutura de Dados

### 7.1 Dados Migrados do Docker

| Coleção | Documentos | Descrição |
|---------|-----------|-----------|
| `s2500_drafts` | 3 | Rascunhos de processos S-2500 |
| `serpro_cache` | 37 | Cache geral de consultas |
| `s2500_worker_cache` | 3 | Cache de dados de trabalhadores |
| `serpro_cpf_cache` | 5 | Cache de consultas CPF |
| `serpro_caepf_cache` | 4 | Cache de consultas CAEPF |
| `serpro_simples_cache` | 3 | Cache de Simples Nacional |
| **Total** | **55** | Todos restaurados com sucesso |

### 7.2 Localização dos Dados

```
C:\Program Files\MongoDB\Server\8.0\data\     # Dados MongoDB
C:\Users\NITRO\...\python-backend\s2501.db    # SQLite
C:\Users\NITRO\...\backups\                   # Backups
```

---

## 8. Integração com SERPRO

```
┌────────────────────────────────────────────────────────────────────┐
│                    FLUXO SERPRO                                    │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────┐       ┌──────────┐       ┌───────────────┐          │
│  │ Frontend │──────►│ Backend  │──────►│ SERPRO Gateway│          │
│  │ Consulta │       │ serpro_  │       │ APIs:         │          │
│  │ CPF/CNPJ │       │ service  │       │ - CPF/DF      │          │
│  └──────────┘       │ .py      │       │ - CNPJ/DF     │          │
│                     └────┬─────┘       │ - CAEPF       │          │
│                          │             │ - Simples     │          │
│                          ▼             └───────────────┘          │
│                    ┌──────────┐                                   │
│                    │ MongoDB  │  Cache TTL: 24h                   │
│                    │ Cache    │  Evita consultas repetidas        │
│                    └──────────┘                                   │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## 10. Testes E2E com Playwright

### 10.1 Configuração dos Testes

```powershell
# Instalar dependências
cd e2e-tests
npm install

# Instalar navegador Chromium
npx playwright install chromium
```

### 10.2 Rodar Testes

```powershell
# Todos os testes
npx playwright test

# Teste específico
npx playwright test s2500-grid-meses

# Com interface visual
npx playwright test --ui

# Modo debug
npx playwright test --debug
```

### 10.3 Status dos Testes (29/01/2026)

| Arquivo | Testes | Status |
|---------|--------|--------|
| `s2500-grid-meses.spec.js` | 15 | ✅ 15/15 passando |
| `s2500-descoberta-seletores.spec.js` | 2 | ✅ Auxiliar |

### 10.4 Correções Aplicadas

**Problema**: Os testes usavam `fillSelect(page, { value: '1' })` mas o Step 2 contém empresas do MongoDB, não valores fixos.

**Solução**: Alterado para usar seletores diretos:
```javascript
// ANTES (errado)
await fillSelect(page, { index: 0, value: '1' });

// DEPOIS (correto)
await page.locator('select').first().selectOption({ index: 1 });
```

---

## 11. Troubleshooting

### 9.1 MongoDB não inicia

```powershell
# Verificar log
Get-Content "C:\Program Files\MongoDB\Server\8.0\log\mongod.log" -Tail 50

# Reiniciar serviço
Restart-Service MongoDB

# Verificar porta
netstat -an | findstr 27017
```

### 9.2 Backend não conecta ao MongoDB

```powershell
# Verificar .env
Get-Content "C:\Users\NITRO\Documents\GitHub\Projeto\python-backend\.env"

# Testar conexão
& "C:\Users\NITRO\AppData\Local\Programs\mongosh\mongosh.exe" --eval "db.adminCommand('ping')"
```

### 9.3 Frontend não encontra npm

```powershell
# Usar caminho completo
& "C:\Program Files\nodejs\npm.cmd" start

# Ou adicionar ao PATH
$env:Path += ";C:\Program Files\nodejs"
```

### 9.4 Porta em uso

```powershell
# Encontrar processo na porta
Get-Process -Id (Get-NetTCPConnection -LocalPort 8001).OwningProcess

# Matar processo
Stop-Process -Id <PID> -Force
```

---

## 📊 Resumo da Migração

| Item | Status | Observação |
|------|--------|------------|
| Backup MongoDB | ✅ | 55 documentos exportados |
| Docker removido | ✅ | Containers e volumes removidos |
| MongoDB 8.2.4 | ✅ | Instalado como Windows Service |
| Dados restaurados | ✅ | Todas as coleções verificadas |
| Python venv | ✅ | 50+ dependências instaladas |
| Backend testado | ✅ | API respondendo em :8001 |
| Frontend testado | ✅ | React rodando em :3000 |
| Testes E2E | ✅ | 15/15 passando (Playwright) |

---

## 🔄 Histórico de Alterações

| Data | Versão | Alteração |
|------|--------|-----------|
| 29/01/2026 | 2.0.0 | Migração completa Docker → Local |
| 29/01/2026 | 2.1.0 | Correção testes E2E + Guia instalação Lobo |

---

> **Migração concluída em 29/01/2026**  
> Sistema 100% funcional sem Docker  
> Testes E2E: 15/15 passando

