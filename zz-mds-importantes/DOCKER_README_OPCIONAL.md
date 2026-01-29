# 🐳 Docker Setup - RealizandoPrev (OPCIONAL)

> ⚠️ **ATENÇÃO:** Este documento é para uso **OPCIONAL** com Docker.  
> O sistema atualmente roda **LOCALMENTE SEM DOCKER**.  
> Para o modo principal, use: `.\start-local.ps1`

---

## 📚 Documentação Principal

- **Modo Local (Recomendado):** [mds-secundarios/planos/MIGRACAO_SEM_DOCKER.md](../mds-secundarios/planos/MIGRACAO_SEM_DOCKER.md)
- **Arquitetura de Bancos:** [docs/ARQUITETURA_BANCOS_DADOS.md](../docs/ARQUITETURA_BANCOS_DADOS.md)
- **Documentação Técnica Completa:** [docs/DOCUMENTACAO_TECNICA_ESOCIAL.md](../docs/DOCUMENTACAO_TECNICA_ESOCIAL.md)

---

## 📋 EVENTOS DO SISTEMA eSocial

| Evento | Descrição | Banco |
|--------|-----------|-------|
| **S-2500** | Processo Trabalhista | MongoDB |
| **S-2501** | Tributos Decorrentes | SQLite |
| **S-2555** | Consolidação | SQLite |
| **S-3500** | Exclusão de Eventos | SQLite |
| **S-5501** | Retorno do Governo | SQLite |

---

## ⚠️ Arquitetura de Bancos de Dados

Este sistema utiliza **2 BANCOS DE DADOS DIFERENTES**:

| Banco | Tipo | Localização | O que armazena |
|-------|------|-------------|----------------|
| **SQLite** | Arquivo local | `python-backend/s2501.db` | **S-2501 COMPLETO**: Eventos, tributos, cálculos, usuários, login, certificados, retornos S-5501, tabelas auxiliares |
| **MongoDB** | Serviço local | `mongodb://localhost:27017` | **S-2500 COMPLETO**: Wizard, processos trabalhistas, rascunhos, cache SERPRO, empresas/funcionários (contexto S-2500) |

### 📋 Detalhamento por Banco:

#### 🗃️ SQLite (`s2501.db`) - Sistema S-2501 + Autenticação
**Localização:** `python-backend/s2501.db`
**ORM:** SQLAlchemy

**Tabelas Principais (~30):**
- `users` - Usuários do sistema (Lobo, Xande, etc.)
- `user_logs` - Logs de ações dos usuários
- `evt_cont_procs` - Eventos S-2501 (Aba 2: Processo)
- `ide_empregadors` - Empregadores (Aba 1)
- `ide_trabs` - Trabalhadores (Aba 3)
- `calc_tribs` - Cálculos tributários (Aba 4)
- `info_crirfs` - IRRF (Aba 5)
- `info_rras` - RRA (Aba 6)
- `rend_isen0561s` - Rendimentos isentos (Aba 7)
- `ded_depens` - Deduções (Aba 8)
- `pen_alims` - Pensão alimentícia (Aba 9)
- `info_proc_rets` - Proc. Não Retenção (Aba 10)
- `info_ir_complems`, `info_deps` - Dependentes (Aba 11)
- `certificados` - Certificados digitais A1 (Aba 12)
- `repos_web_service` - Repositório WebService (Aba 13)
- `ResultCalc`, `parcelamento` - Resultados de cálculos
- `retorno_s5501*` - Retornos do eSocial
- Tabelas auxiliares: `cnae`, `fpas`, `gilrat`, `fae`, `tipo_depen`, `tabCRPrev`

#### 🍃 MongoDB (`esocial_system`) - Sistema S-2500 + Cache
**Conexão:** `mongodb://localhost:27017`
**Driver:** Motor (async) + PyMongo (sync)

**Collections Principais:**
- `esocial_events` - Eventos S-2500 enviados
- `s2500_drafts` - Rascunhos do Wizard S-2500 (8 Steps)
- `s2500_worker_cache` - Cache trabalhador S-2500 → S-2501 (TTL: 90 dias)
- `companies` - Empresas cadastradas (contexto S-2500)
- `employees` - Funcionários (contexto S-2500)
- `certified_companies` - Cache SERPRO empresas (TTL: 90 dias)
- `serpro_cpf_cache` - Cache consultas CPF
- `serpro_caepf_cache` - Cache consultas CAEPF
- `serpro_simples_cache` - Cache Simples Nacional
- `users` - Usuários (fallback do SQLite)
- `audit_logs` - Logs de auditoria

### ⚡ Onde buscar cada dado:

| Funcionalidade | Banco | Tabela/Collection |
|----------------|-------|-------------------|
| Login/Autenticação | SQLite | `users` |
| Criar evento S-2501 | SQLite | `evt_cont_procs` + relacionadas |
| Cálculo de tributos | SQLite | `ResultCalc`, `calc_tribs` |
| Upload certificado | SQLite | `certificados` |
| Retorno S-5501 | SQLite | `retorno_s5501*` |
| Criar evento S-2500 (Wizard) | MongoDB | `esocial_events` |
| Rascunho S-2500 | MongoDB | `s2500_drafts` |
| Cadastrar empresa (S-2500) | MongoDB | `companies` |
| Cadastrar funcionário (S-2500) | MongoDB | `employees` |
| Cache SERPRO | MongoDB | `serpro_*_cache` |
| Consultar CPF/CNPJ SERPRO | - | API externa (com cache MongoDB) |

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                       Docker Network                                 │
│                    (realizandoprev-network)                          │
│                                                                      │
│  ┌─────────────┐   ┌───────────────────┐   ┌─────────────┐          │
│  │  Frontend   │   │      Backend      │   │   MongoDB   │          │
│  │   (React)   │──▶│     (FastAPI)     │──▶│             │          │
│  │  :3000      │   │      :8001        │   │   :27017    │          │
│  └─────────────┘   │                   │   └─────────────┘          │
│                    │  ┌─────────────┐  │                            │
│                    │  │   SQLite    │  │                            │
│                    │  │  s2501.db   │  │                            │
│                    │  └─────────────┘  │                            │
│                    └───────────────────┘                            │
└─────────────────────────────────────────────────────────────────────┘
         │                    │                      │
         ▼                    ▼                      ▼
    localhost:3000       localhost:8001         localhost:27017
```

## Pré-requisitos

1. **Docker Desktop** instalado e rodando
   - Windows: https://www.docker.com/products/docker-desktop

2. **Git** (para clonar o projeto)

## Comandos Rápidos

### Usando PowerShell Script (Recomendado)

```powershell
# Iniciar tudo
.\start.ps1

# Iniciar com rebuild
.\start.ps1 -Build

# Parar tudo
.\start.ps1 -Stop

# Ver logs
.\start.ps1 -Logs

# Ver status
.\start.ps1 -Status

# Modo desenvolvimento (só MongoDB via Docker)
.\start.ps1 -Dev
```

### Usando Docker Compose Diretamente

```bash
# Iniciar todos os serviços
docker-compose up -d

# Iniciar com rebuild
docker-compose up --build -d

# Parar todos os serviços
docker-compose down

# Ver logs
docker-compose logs -f

# Ver logs de um serviço específico
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb

# Ver status
docker-compose ps

# Reiniciar um serviço
docker-compose restart backend
```

## URLs

| Serviço | URL | Descrição |
|---------|-----|-----------|
| Frontend | http://localhost:3000 | Interface React |
| Backend | http://localhost:8001 | API FastAPI |
| API Docs | http://localhost:8001/docs | Swagger UI |
| MongoDB | mongodb://localhost:27017 | Banco de dados |

## Estrutura de Arquivos

```
Projeto/
├── docker-compose.yml      # Orquestração dos containers
├── .env                    # Variáveis de ambiente
├── start.ps1               # Script PowerShell
│
├── frontend/
│   ├── Dockerfile          # Build do frontend
│   ├── .dockerignore       # Arquivos ignorados
│   └── ...
│
├── python-backend/
│   ├── Dockerfile          # Build do backend
│   ├── .dockerignore       # Arquivos ignorados
│   ├── mongodb_config.py   # Configuração MongoDB
│   └── ...
│
└── sistema2500/            # Sistema S-2500 (referência)
    └── ...
```

## Volumes Persistentes

| Volume | Descrição |
|--------|-----------|
| `realizandoprev_mongodb_data` | Dados do MongoDB |
| `realizandoprev_mongodb_config` | Configurações MongoDB |
| `realizandoprev_backend_data` | Dados do backend (SQLite) |

### Limpar volumes (CUIDADO: apaga dados!)

```bash
# Ver volumes
docker volume ls

# Remover volumes do projeto
docker-compose down -v
```

## Desenvolvimento

### Opção 1: Tudo via Docker (Mais simples)

```powershell
.\start.ps1 -Build
```

Hot reload funciona automaticamente - edite os arquivos e o container recarrega.

### Opção 2: Só MongoDB via Docker (Mais rápido)

```powershell
# Iniciar só MongoDB
.\start.ps1 -Dev

# Em outro terminal - Backend
cd python-backend
python -m uvicorn main:app --port 8001 --reload

# Em outro terminal - Frontend
cd frontend
npm start
```

## Variáveis de Ambiente

Edite o arquivo `.env` na raiz do projeto:

```env
# MongoDB
MONGODB_URL=mongodb://mongodb:27017
DATABASE_NAME=esocial_system

# JWT
JWT_SECRET=sua_chave_secreta_aqui

# SERPRO (para consulta CNPJ/CPF)
SERPRO_CNPJ_CONSUMER_KEY=sua_key
SERPRO_CNPJ_SECRET=seu_secret
```

## Troubleshooting

### 🚨 BUG CRÍTICO: Empresas criadas sem user_id (NÃO APARECEM NA LISTA)

**PROBLEMA:** Ao criar empresa via SERPRO (`POST /api/companies/from-serpro/{cnpj}`), a empresa é criada com `user_id = NULL` e **não aparece na lista de empresas do usuário**.

**CAUSA:** O endpoint no arquivo `python-backend/main.py` não estava atribuindo `user_id` ao criar novas empresas.

**SINTOMAS:**
- Você cria uma empresa via SERPRO
- API retorna `200 OK` e `"message": "Empresa criada com dados do SERPRO"`
- Mas a empresa NÃO aparece na lista de empresas
- No banco, `user_id = NULL`

**CORREÇÃO PERMANENTE** (já aplicada no código em `main.py` linha ~3172):

```python
# ANTES (BUGADO):
new_company = models.IdeEmpregador(
    tplnsc=1,
    nrinsc=cnpj_clean,
    razao_social=data.get("nomeEmpresarial", ""),
    ...
)

# DEPOIS (CORRIGIDO):
new_company = models.IdeEmpregador(
    tplnsc=1,
    nrinsc=cnpj_clean,
    razao_social=data.get("nomeEmpresarial", ""),
    ...
    user_id=current_user.id  # ← ADICIONAR ESTA LINHA!
)
```

**CORREÇÃO EMERGENCIAL** (se já criou empresas sem user_id):

```bash
# Verificar empresas sem user_id
docker exec realizandoprev-backend python -c "
import sqlite3
conn = sqlite3.connect('/app/s2501.db')
cursor = conn.execute('SELECT id, nrinsc, razao_social, user_id FROM ide_empregadors WHERE user_id IS NULL')
print('Empresas sem user_id:')
[print(row) for row in cursor.fetchall()]
"

# Corrigir atribuindo user_id=2 (Xande) para todas sem user_id
docker exec realizandoprev-backend python -c "
import sqlite3
conn = sqlite3.connect('/app/s2501.db')
conn.execute('UPDATE ide_empregadors SET user_id = 2 WHERE user_id IS NULL')
conn.commit()
print('Empresas corrigidas!')
"
```

**VERIFICAÇÃO:**
```bash
# Listar todas empresas com seus user_id
docker exec realizandoprev-backend python -c "
import sqlite3
conn = sqlite3.connect('/app/s2501.db')
cursor = conn.execute('SELECT id, nrinsc, razao_social, user_id FROM ide_empregadors ORDER BY id')
[print(row) for row in cursor.fetchall()]
"
```

---

### Container não inicia

```bash
# Ver logs detalhados
docker-compose logs backend

# Rebuildar
docker-compose up --build -d backend
```

### Porta já em uso

```powershell
# Ver o que está usando a porta
Get-NetTCPConnection -LocalPort 3000

# Matar processo
Stop-Process -Id <PID> -Force
```

### MongoDB não conecta

```bash
# Verificar se está rodando
docker-compose ps mongodb

# Ver logs
docker-compose logs mongodb

# Testar conexão
docker exec -it realizandoprev-mongodb mongosh
```

### Limpar tudo e recomeçar

```bash
# Parar e remover containers, networks, volumes
docker-compose down -v --rmi local

# Rebuildar do zero
docker-compose up --build -d
```

## Produção

Para produção, use um docker-compose.prod.yml:

```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    # ... configurações de produção
```

E crie um Dockerfile.prod para o frontend com build estático:

```dockerfile
# Estágio de build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Estágio de produção
FROM nginx:alpine
COPY --from=builder /app/build /usr/share/nginx/html
EXPOSE 80
```
