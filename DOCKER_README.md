# 🐳 Docker Setup - RealizandoPrev

---

## ⚠️ IMPORTANTE: Arquitetura de Bancos de Dados

Este sistema utiliza **2 BANCOS DE DADOS DIFERENTES**:

| Banco | Tipo | Arquivo/Container | O que armazena |
|-------|------|-------------------|----------------|
| **SQLite** | Local (arquivo) | `python-backend/s2501.db` | Usuários, login, permissões, cálculos, eventos S-2501, trabalhadores, empresas, certificados, logs de usuário |
| **MongoDB** | Container Docker | `realizandoprev-mongodb:27017` | Empresas (companies), funcionários (employees), rascunhos S-2500, processos judiciais |

### 📋 Detalhamento por Banco:

#### 🗃️ SQLite (`s2501.db`) - Dados Principais do Sistema
- `users` - Usuários do sistema (Lobo, Xande, etc.)
- `user_logs` - Logs de ações dos usuários
- `evt_cont_procs` - Eventos S-2501 processados
- `ide_trabs` - Dados dos trabalhadores
- `ide_empregadors` - Dados dos empregadores
- `calc_tribs` - Cálculos tributários
- `ResultCalc` - Resultados de cálculos
- `parcelamento` - Parcelamentos IRRF
- `certificados` - Certificados digitais A1
- `retorno_s5501` - Retornos do eSocial
- `repos_web_service` - Repositório de XMLs
- Tabelas auxiliares: `tabCRPrev`, `tipo_depen`, `cnae`, `fpas`, `gilrat`, `fae`, etc.

#### 🍃 MongoDB (`esocial_system`) - Dados S-2500 e Integrações
- `companies` - Empresas cadastradas
- `employees` - Funcionários
- `s2500_drafts` - Rascunhos de eventos S-2500
- `processes` - Processos judiciais

### ⚡ Onde buscar cada dado:

| Funcionalidade | Banco | Tabela/Collection |
|----------------|-------|-------------------|
| Login/Autenticação | SQLite | `users` |
| Criar evento S-2501 | SQLite | `evt_cont_procs` |
| Cadastrar empresa | MongoDB | `companies` |
| Cadastrar funcionário | MongoDB | `employees` |
| Upload certificado | SQLite | `certificados` |
| Consultar CPF/CNPJ SERPRO | - | API externa |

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
