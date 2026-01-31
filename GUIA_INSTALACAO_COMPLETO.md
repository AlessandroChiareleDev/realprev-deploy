# 🚀 Guia Completo de Instalação - Sistema eSocial S-2500/S-2501

> **Data**: 29 de Janeiro de 2026  
> **Versão**: 1.0  
> **Sistema**: React + FastAPI + MongoDB

---

## 📋 Índice

1. [Pré-requisitos](#-pré-requisitos)
2. [Estrutura do Projeto](#-estrutura-do-projeto)
3. [Instalação Backend Python](#-instalação-backend-python)
4. [Instalação Frontend React](#-instalação-frontend-react)
5. [Executando o Sistema](#-executando-o-sistema)
6. [Verificação de Funcionamento](#-verificação-de-funcionamento)
7. [Troubleshooting](#-troubleshooting)
8. [Comandos Úteis](#-comandos-úteis)

---

## ✅ Pré-requisitos

Antes de iniciar, certifique-se de ter instalado:

### Obrigatórios:
- **Python 3.8+** (com pip)
- **Node.js 14+** (com npm)
- **MongoDB** (local ou remoto)
- **Git** (para clonar o repositório)

### Opcionais:
- **Visual Studio Code** (recomendado)
- **MongoDB Compass** (interface gráfica para MongoDB)
- **Postman** (testar APIs)

### Verificar instalações:
```powershell
# Verificar Python
python --version

# Verificar pip
pip --version

# Verificar Node.js
node --version

# Verificar npm
npm --version

# Verificar MongoDB
mongod --version
```

---

## 📁 Estrutura do Projeto

```
Projeto/
├── python-backend/          # Backend FastAPI
│   ├── main.py             # Ponto de entrada da API
│   ├── requirements.txt    # Dependências Python
│   ├── esocial/            # Módulos eSocial
│   ├── database/           # Configuração BD
│   └── venv/               # Ambiente virtual (será criado)
│
├── frontend/               # Frontend React
│   ├── package.json        # Dependências npm
│   ├── public/             # Arquivos estáticos
│   ├── src/                # Código-fonte React
│   └── node_modules/       # Dependências (será criado)
│
├── e2e-tests/              # Testes Playwright
├── docs/                   # Documentação
└── .venv/                  # Ambiente virtual raiz (compartilhado)
```

---

## 🐍 Instalação Backend Python

### Passo 1: Navegar até a pasta do projeto

```powershell
cd c:\Users\[SEU_USUARIO]\OneDrive\Documentos\GitHub\Projeto
```

### Passo 2: Criar ambiente virtual (se não existir)

**IMPORTANTE**: Este projeto usa um ambiente virtual na raiz (`.venv/`)

```powershell
# Verificar se já existe
if (-not (Test-Path .\.venv)) { 
    python -m venv .venv 
}
```

### Passo 3: Ativar o ambiente virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

**Nota**: Se houver erro de permissão, execute:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Passo 4: Instalar dependências Python

```powershell
cd python-backend
pip install -r requirements.txt
```

### Dependências instaladas:

```
fastapi==0.128.0              # Framework web
uvicorn==0.40.0               # Servidor ASGI
sqlalchemy==2.0.45            # ORM SQL
pydantic==2.12.5              # Validação de dados
python-jose[cryptography]     # JWT tokens
passlib[bcrypt]               # Hash de senhas
bcrypt<5.0                    # Criptografia
python-multipart              # Upload de arquivos
lxml==6.0.2                   # Parser XML
signxml==4.2.2                # Assinatura XML
pytz==2025.2                  # Timezone
cryptography==46.0.3          # Criptografia
zeep==4.3.2                   # Cliente SOAP
requests==2.32.5              # Cliente HTTP
APScheduler==3.11.2           # Agendamento de tarefas
python-dateutil               # Manipulação de datas
python-dotenv==1.2.1          # Variáveis de ambiente
httpx==0.28.1                 # Cliente HTTP async
motor==3.7.1                  # Driver MongoDB async
pymongo==4.16.0               # Driver MongoDB
```

### Passo 5: Configurar variáveis de ambiente

Crie um arquivo `.env` em `python-backend/`:

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=esocial_db

# Servidor
HOST=0.0.0.0
PORT=8001

# JWT
SECRET_KEY=sua-chave-secreta-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# eSocial
ESOCIAL_AMBIENTE=1  # 1=Produção, 2=Produção Restrita
```

---

## ⚛️ Instalação Frontend React

### Passo 1: Navegar até a pasta frontend

```powershell
cd c:\Users\[SEU_USUARIO]\OneDrive\Documentos\GitHub\Projeto\frontend
```

### Passo 2: Instalar dependências npm

```powershell
npm install
```

**Tempo estimado**: 3-5 minutos  
**Pacotes instalados**: ~1367 pacotes

### Dependências principais:

```json
{
  "react": "^19.2.0",
  "react-dom": "^19.2.0",
  "react-router-dom": "^7.9.5",
  "react-scripts": "^5.0.1",
  "axios": "^1.13.2",
  "jspdf": "^3.0.4",
  "jspdf-autotable": "^5.0.2"
}
```

### Passo 3: (Opcional) Corrigir vulnerabilidades

```powershell
npm audit fix
```

**Nota**: Algumas vulnerabilidades podem precisar de `npm audit fix --force`, mas isso pode causar breaking changes.

---

## 🎯 Executando o Sistema

### Método 1: Dois Terminais Separados

#### Terminal 1 - Backend Python

```powershell
# Navegar e ativar venv
cd c:\Users\[SEU_USUARIO]\OneDrive\Documentos\GitHub\Projeto
.\.venv\Scripts\Activate.ps1

# Entrar na pasta do backend
cd python-backend

# Executar servidor
python main.py
```

**Saída esperada:**
```
INFO:     Started server process [4824]
INFO:     Waiting for application startup.
2026-01-29 17:06:37 - INFO - 🚀 Scheduler iniciado!
2026-01-29 17:06:38 - INFO - Conectando ao MongoDB (async): mongodb://localhost:27017
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

#### Terminal 2 - Frontend React

```powershell
# Navegar para frontend
cd c:\Users\[SEU_USUARIO]\OneDrive\Documentos\GitHub\Projeto\frontend

# Opcional: Não abrir navegador automaticamente
$env:BROWSER='none'

# Executar dev server
npm start
```

**Saída esperada:**
```
Compiled successfully!

You can now view frontend in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000

Note that the development build is not optimized.
To create a production build, use npm run build.

webpack compiled successfully
```

### Método 2: Scripts PowerShell

Crie arquivos `.ps1` na raiz do projeto:

**`start-backend.ps1`:**
```powershell
# Ativar ambiente virtual e executar backend
Set-Location $PSScriptRoot
& .\.venv\Scripts\Activate.ps1
Set-Location python-backend
python main.py
```

**`start-frontend.ps1`:**
```powershell
# Executar frontend
Set-Location $PSScriptRoot\frontend
$env:BROWSER='none'
npm start
```

**Executar:**
```powershell
# Terminal 1
.\start-backend.ps1

# Terminal 2  
.\start-frontend.ps1
```

---

## 🔍 Verificação de Funcionamento

### Backend (FastAPI)

1. **Servidor rodando**: http://localhost:8001
2. **Documentação Swagger**: http://localhost:8001/docs
3. **Redoc**: http://localhost:8001/redoc
4. **Health Check**: http://localhost:8001/health

**Teste via PowerShell:**
```powershell
Invoke-WebRequest -Uri http://localhost:8001/health -Method GET
```

### Frontend (React)

1. **Aplicação**: http://localhost:3000
2. **Hot Reload**: Edite um arquivo em `src/` e veja mudanças automáticas

**Teste no navegador:**
- Abra http://localhost:3000
- Deve ver a tela de login ou página inicial
- Console do navegador sem erros (F12)

### MongoDB

**Verificar conexão:**
```powershell
# Via MongoDB Shell
mongosh

# Listar bancos de dados
show dbs

# Usar banco do projeto
use esocial_db

# Listar coleções
show collections
```

### Integração Backend ↔ Frontend

1. Login no frontend
2. Verificar requisições na aba Network (F12)
3. Backend deve registrar logs das requisições

---

## ⚠️ Troubleshooting

### Erro: "python não é reconhecido"

**Problema**: Python não está no PATH

**Solução 1**: Reinstalar Python marcando "Add to PATH"  
**Solução 2**: Adicionar manualmente ao PATH:
```powershell
$env:Path += ";C:\Python311;C:\Python311\Scripts"
```

### Erro: "npm não é reconhecido"

**Problema**: Node.js não está no PATH

**Solução**: Reinstalar Node.js ou adicionar ao PATH:
```powershell
$env:Path += ";C:\Program Files\nodejs"
```

### Erro: "cannot be loaded because running scripts is disabled"

**Problema**: ExecutionPolicy do PowerShell

**Solução**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Erro: "Module not found" no frontend

**Problema**: Dependências não instaladas

**Solução**:
```powershell
cd frontend
Remove-Item node_modules -Recurse -Force
Remove-Item package-lock.json -Force
npm install
```

### Erro: "ModuleNotFoundError" no backend

**Problema**: Ambiente virtual não ativado ou dependências não instaladas

**Solução**:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r python-backend\requirements.txt
```

### Erro: "Connection refused" ao conectar MongoDB

**Problema**: MongoDB não está rodando

**Solução**:
```powershell
# Iniciar MongoDB
mongod --dbpath C:\data\db

# Ou via serviço Windows
net start MongoDB
```

### Frontend compila mas tela em branco

**Problema**: Erro no console do navegador

**Solução**:
1. Abrir F12 (DevTools)
2. Verificar aba Console
3. Verificar aba Network (requisições falhando?)
4. Limpar cache e recarregar (Ctrl+Shift+R)

### Backend não responde

**Problema**: Porta 8001 ocupada

**Solução**:
```powershell
# Verificar processo na porta
netstat -ano | findstr :8001

# Matar processo (substitua [PID])
taskkill /PID [PID] /F
```

### Vulnerabilidades no npm

**Problema**: `npm audit` mostra vulnerabilidades

**Solução**:
```powershell
# Tentar fix automático
npm audit fix

# Fix com breaking changes (cuidado!)
npm audit fix --force

# Ver detalhes
npm audit
```

---

## 🛠️ Comandos Úteis

### Backend Python

```powershell
# Ativar ambiente virtual
.\.venv\Scripts\Activate.ps1

# Desativar ambiente virtual
deactivate

# Instalar nova dependência
pip install nome-pacote

# Atualizar requirements.txt
pip freeze > python-backend\requirements.txt

# Executar com reload automático
cd python-backend
uvicorn main:app --reload --port 8001

# Verificar pacotes instalados
pip list

# Atualizar pip
python -m pip install --upgrade pip
```

### Frontend React

```powershell
# Instalar nova dependência
npm install nome-pacote

# Instalar como dev dependency
npm install -D nome-pacote

# Remover pacote
npm uninstall nome-pacote

# Limpar cache npm
npm cache clean --force

# Build para produção
npm run build

# Executar testes
npm test

# Verificar atualizações
npm outdated

# Atualizar pacotes
npm update
```

### MongoDB

```powershell
# Iniciar MongoDB
mongod

# Cliente MongoDB Shell
mongosh

# Backup banco
mongodump --db esocial_db --out C:\backup

# Restaurar banco
mongorestore --db esocial_db C:\backup\esocial_db

# Ver logs MongoDB
Get-Content "C:\Program Files\MongoDB\Server\7.0\log\mongod.log" -Tail 50
```

### Git

```powershell
# Status
git status

# Adicionar mudanças
git add .

# Commit
git commit -m "mensagem"

# Push
git push origin main

# Pull
git pull origin main

# Ver logs
git log --oneline -10
```

---

## 📊 Informações do Sistema Instalado

### Backend
- **Framework**: FastAPI 0.128.0
- **Servidor**: Uvicorn 0.40.0
- **Porta padrão**: 8001
- **Hot reload**: Suportado
- **Documentação**: Swagger UI automático

### Frontend  
- **Framework**: React 19.2.0
- **Build tool**: react-scripts 5.0.1
- **Porta padrão**: 3000
- **Hot reload**: Webpack Dev Server

### Banco de Dados
- **Sistema**: MongoDB
- **Driver**: PyMongo 4.16.0 + Motor 3.7.1
- **Conexão padrão**: mongodb://localhost:27017

### Features Adicionais
- **Scheduler**: APScheduler (S-5501 a cada 15 min)
- **Autenticação**: JWT com python-jose
- **Assinatura Digital**: SignXML
- **PDF**: jsPDF + jsPDF-AutoTable

---

## 📝 Próximos Passos

Após a instalação bem-sucedida:

1. **Configurar certificado digital** (para assinatura XML)
2. **Popular banco de dados** com dados de teste
3. **Executar testes E2E** (Playwright)
4. **Configurar ambiente de produção**
5. **Configurar CI/CD** (GitHub Actions)

---

## 📞 Suporte

- **Documentação Técnica**: `docs/` no projeto
- **Logs Backend**: Console do terminal Python
- **Logs Frontend**: Console do navegador (F12)
- **Erros MongoDB**: `mongod.log`

---

## 📄 Licença

Este projeto é parte do Sistema eSocial S-2500/S-2501.

---

**Última atualização**: 29 de Janeiro de 2026  
**Versão do documento**: 1.0  
**Autor**: Sistema Copilot
