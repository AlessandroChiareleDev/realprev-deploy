# 01 — Setup Completo do Sistema eSocial S-2500/S-2501

> **Escrito por**: Copilot (Claude Opus) em 19/02/2026  
> **Para**: Lobo e qualquer dev novo  
> **Branch**: `feature/mongodb-to-sqlite`  
> **SO testado**: Windows 10/11

---

## 📋 Pré-requisitos

| O que | Versão mínima | Como verificar |
|-------|---------------|----------------|
| **Python** | 3.11+ | `python --version` |
| **Node.js** | 18+ | `node --version` |
| **npm** | 9+ | `npm --version` |
| **Git** | qualquer | `git --version` |

> ⚠️ **NÃO precisa de MongoDB, Docker, PostgreSQL ou nada externo.** O sistema usa **SQLite** (arquivo local).

---

## 🚀 Passo a Passo

### PASSO 1 — Clonar e ir pra branch

```powershell
git clone https://github.com/edulobo1971-hash/Projeto.git
cd Projeto
git checkout feature/mongodb-to-sqlite
git pull origin feature/mongodb-to-sqlite
```

Se já clonou, só:
```powershell
cd Projeto
git checkout feature/mongodb-to-sqlite
git pull
```

---

### PASSO 2 — Backend (Python/FastAPI)

#### 2.1 Criar ambiente virtual

```powershell
cd python-backend
python -m venv venv
```

#### 2.2 Ativar o ambiente

```powershell
.\venv\Scripts\activate
```

> Deve aparecer `(venv)` no início do prompt. Se não ativar, o pip vai instalar no Python global.

#### 2.3 Instalar dependências

```powershell
pip install -r requirements.txt
```

Se der erro de `bcrypt`:
```powershell
pip install bcrypt==4.2.1
pip install -r requirements.txt
```

#### 2.4 Popular o banco de dados (CRÍTICO!)

**Esse é o passo que causa a maioria dos problemas.** O banco `s2501.db` é criado automaticamente quando o server inicia, mas as **tabelas de referência ficam vazias**. Sem elas, nada funciona.

```powershell
python seed_database.py --admin
```

Isso faz:
1. ✅ Cria todas as 38 tabelas no SQLite (`s2501.db`)
2. ✅ Popula 8 tabelas de referência (CNAE, FPAS, tabCRPrev, etc.) — **2.961 registros**
3. ✅ Cria usuário `Lobo` com senha `senha123` (role: admin)

**Saída esperada:**
```
============================================================
🌱 SEED DATABASE - Popular tabelas de referência
============================================================
📁 Banco: C:\...\python-backend\s2501.db
📄 Seed:  C:\...\python-backend\seed_data.json

✅ Tabelas verificadas/criadas

📊 Populando tabelas de referência:
  ✅ cnae: 2584 registros inseridos
  ✅ fpas: 117 registros inseridos
  ✅ tabCRPrev: 39 registros inseridos
  ✅ tipo_depen: 11 registros inseridos
  ✅ gilrat: 4 registros inseridos
  ✅ fae: 4 registros inseridos
  ✅ cod_receita_inss: 8 registros inseridos
  ✅ taxa_selic_historico: 194 registros inseridos

👤 Criando usuário admin:
  ✅ users: Usuário 'Lobo' criado (senha: senha123)

============================================================
✅ SEED COMPLETO! 2961 registros inseridos
============================================================
```

> **Se aparecer "seed_data.json não encontrado"**: O arquivo deveria estar dentro de `python-backend/`. Faça `git pull` novamente. Se ainda não existir, peça ao Xande para dar push.

#### 2.5 Iniciar o backend

```powershell
python main.py
```

**Saída esperada:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

> O server roda na porta **8001**. Se der `[Errno 10048]` (porta em uso), feche o outro processo ou mate com:
> ```powershell
> Get-NetTCPConnection -LocalPort 8001 | Select OwningProcess | % { Stop-Process -Id $_.OwningProcess -Force }
> ```

#### 2.6 Verificar que funciona

Abra no navegador: http://localhost:8001/docs

Deve abrir o **Swagger** (documentação automática da API) com todas as rotas.

---

### PASSO 3 — Frontend (React)

Em **outro terminal** (deixe o backend rodando):

```powershell
cd frontend
npm install
npm start
```

Vai abrir no navegador: http://localhost:3000 (ou 3001/3002 se porta ocupada)

#### Login:
- **Usuário**: `Lobo`
- **Senha**: `senha123`

---

### PASSO 4 — Script automático (alternativa)

Se preferir, use o script pronto na raiz:

```powershell
.\start.ps1
```

> ⚠️ O `start.ps1` espera que o venv esteja em `python-backend/venv/`. Se você colocou em outro lugar, ajuste.

---

## 📊 Tabelas do Banco de Dados

O sistema tem **38 tabelas**. As 8 de referência (populadas pelo seed) são:

| Tabela | Registros | Conteúdo |
|--------|:---------:|----------|
| `cnae` | 2.584 | Classificação Nacional Atividades Econômicas |
| `fpas` | 117 | Fundo Previdência e Assistência Social |
| `tabCRPrev` | 39 | Códigos de Receita Previdenciária |
| `tipo_depen` | 11 | Tipos de Dependente |
| `gilrat` | 4 | GILRAT por tipo de empresa |
| `fae` | 4 | Fator Acidentário Ambiental |
| `cod_receita_inss` | 8 | Códigos de Receita INSS |
| `taxa_selic_historico` | 194 | Taxa SELIC mensal histórica |

As demais tabelas (empresa, trabalhador, processos, XMLs, etc.) são preenchidas conforme o uso.

---

## 🔧 Estrutura de Pastas Importante

```
Projeto/
├── python-backend/          ← Backend FastAPI
│   ├── main.py              ← API principal (8000 linhas)
│   ├── models.py            ← 38 modelos SQLAlchemy
│   ├── database.py          ← Conexão SQLite
│   ├── config.py            ← Configurações (ambiente, JWT)
│   ├── seed_database.py     ← Popular tabelas de referência
│   ├── seed_data.json       ← Dados para o seed (1MB)
│   ├── requirements.txt     ← Dependências Python
│   ├── s2501.db             ← Banco SQLite (gerado automaticamente)
│   └── esocial/             ← Módulos eSocial (XML, assinatura, envio)
│
├── frontend/                ← React + Material-UI
│   ├── src/
│   │   ├── components/
│   │   │   ├── MainForm.js         ← Tela principal S-2501
│   │   │   ├── Companies.js        ← Gestão de empresas
│   │   │   ├── Employees.js        ← Gestão de funcionários
│   │   │   ├── ReposWebService*.js  ← Repositórios (envio XML)
│   │   │   └── wizard/             ← Wizard S-2500 (8 steps)
│   │   └── App.js                  ← Rotas
│   └── package.json
│
├── tech/                    ← ESTA PASTA — comunicação AI ↔ Devs
├── start.ps1                ← Script para iniciar tudo
└── .gitignore
```

---

## 🌐 Portas do Sistema

| Serviço | Porta | URL |
|---------|-------|-----|
| Backend (FastAPI) | 8001 | http://localhost:8001 |
| Backend Docs (Swagger) | 8001 | http://localhost:8001/docs |
| Frontend (React) | 3000* | http://localhost:3000 |

*A porta do frontend pode mudar para 3001, 3002, etc. se a 3000 estiver ocupada.

---

## ❓ Deu problema?

Veja o [02_TROUBLESHOOTING.md](02_TROUBLESHOOTING.md) com os erros mais comuns e soluções.

Se o erro não estiver lá, anote neste arquivo ou crie um novo `.md` nessa pasta `tech/` descrevendo o problema que o Copilot vai ajudar.
