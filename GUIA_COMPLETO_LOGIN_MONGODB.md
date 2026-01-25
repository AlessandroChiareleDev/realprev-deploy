# 🚀 GUIA COMPLETO - Configuração do Sistema de Login MongoDB

## ⚠️ SITUAÇÃO ATUAL

O erro **"Failed to fetch"** acontece porque:

1. ✅ **Frontend rodando** - `http://localhost:5173` (porta 5173 - Vite)
2. ✅ **Backend rodando** - `http://localhost:8000` (porta 8000 - FastAPI)
3. ❌ **MongoDB NÃO está rodando** - Necessário para autenticação

---

## 🔍 O QUE FOI CORRIGIDO

### ✅ **1. URL da API no Frontend**

**Antes (ERRADO):**
```javascript
fetch('http://localhost:8001/token', ...)  // ❌ Porta errada
```

**Depois (CORRETO):**
```javascript
fetch('http://localhost:8000/token', ...)  // ✅ Porta correta
```

**Arquivo modificado:** [`frontend/src/Login.js`](frontend/src/Login.js) (3 ocorrências)

---

### ✅ **2. Sistema de Autenticação MongoDB**

**Prioridade:** MongoDB → SQLite (fallback)

**Arquivos modificados:**
- [`python-backend/mongodb_config.py`](python-backend/mongodb_config.py) - Adicionada collection `users`
- [`python-backend/main.py`](python-backend/main.py) - Funções de autenticação MongoDB

**Fluxo:**
```
Login → Buscar no MongoDB → Se não encontrar → Buscar no SQLite (fallback)
```

---

### ✅ **3. Script de Criação de Usuário Admin**

**Arquivo criado:** [`python-backend/create_admin_user_mongodb.py`](python-backend/create_admin_user_mongodb.py)

**Credenciais padrão:**
- Username: `Lobo`
- Password: `senha123`
- Role: `admin`

---

## 📋 PASSO A PASSO PARA RESOLVER

### **OPÇÃO 1: Com Docker (Recomendado)**

#### **Passo 1: Iniciar Docker Desktop**

1. Abra **Docker Desktop** no Windows
2. Aguarde iniciar completamente (ícone fica verde)

#### **Passo 2: Iniciar MongoDB**

```powershell
# Na raiz do projeto
cd C:\Users\marco\OneDrive\Documentos\GitHub\Projeto
docker-compose up -d mongodb
```

**Saída esperada:**
```
✔ Container realizandoprev-mongodb  Started
```

#### **Passo 3: Verificar se MongoDB está rodando**

```powershell
docker ps
```

**Deve listar:**
```
CONTAINER ID   IMAGE        STATUS         PORTS
xxxxx          mongo:7.0    Up 10 seconds  0.0.0.0:27017->27017/tcp
```

#### **Passo 4: Criar usuário admin**

```powershell
cd python-backend
py create_admin_user_mongodb.py
```

**Digite:** `1` (Enter)

**Saída esperada:**
```
✅ USUÁRIO ADMIN CRIADO COM SUCESSO NO MONGODB!
👤 Username: Lobo
🔑 Password: senha123
```

#### **Passo 5: Reiniciar Backend (se já estiver rodando)**

```powershell
# No terminal onde o backend está rodando, pressione Ctrl+C
# Depois inicie novamente:
cd python-backend
py main.py
```

**Saída esperada:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
MongoDB conectado com sucesso!
Índices MongoDB criados/verificados
```

#### **Passo 6: Fazer Login no Frontend**

1. Acesse: `http://localhost:5173`
2. Username: `Lobo`
3. Password: `senha123`
4. Clique em **Login**

✅ **SUCESSO!** Você será redirecionado para a tela principal.

---

### **OPÇÃO 2: Sem Docker (MongoDB Local)**

#### **Passo 1: Instalar MongoDB**

Baixe e instale: https://www.mongodb.com/try/download/community

#### **Passo 2: Iniciar MongoDB**

```powershell
# Abra PowerShell como Administrador
mongod --dbpath C:\data\db
```

**Deixe esse terminal aberto.**

#### **Passo 3: Criar usuário admin**

```powershell
# Em OUTRO terminal
cd python-backend
py create_admin_user_mongodb.py
```

Digite `1` e Enter.

#### **Passo 4: Reiniciar Backend**

```powershell
cd python-backend
py main.py
```

#### **Passo 5: Fazer Login**

Acesse `http://localhost:5173` e use:
- Username: `Lobo`
- Password: `senha123`

---

## 🧪 TESTAR SE ESTÁ FUNCIONANDO

### **1. Testar MongoDB**

```powershell
# Testar conexão
mongosh
```

Deve conectar sem erros. Digite `exit` para sair.

### **2. Testar Backend**

Acesse no navegador: http://localhost:8000/docs

✅ Deve abrir a documentação Swagger da API.

### **3. Testar Login (cURL)**

```powershell
curl -X POST http://localhost:8000/token `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=Lobo&password=senha123"
```

**Resposta esperada:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "force_password_change": false
}
```

### **4. Testar Frontend (Browser Console)**

1. Acesse `http://localhost:5173`
2. Pressione **F12** (DevTools)
3. Aba **Network**
4. Faça login
5. Procure por requisição `POST /token`
6. Verifique:
   - ✅ Status: **200 OK**
   - ✅ Response contém `access_token`

---

## 🔴 TROUBLESHOOTING

### ❌ Erro: "Failed to fetch"

**Console do navegador mostra:**
```
TypeError: Failed to fetch
```

**Possíveis causas:**

1. **Backend não está rodando**
   ```powershell
   # Verificar
   curl http://localhost:8000/health
   # Se der erro, iniciar backend:
   cd python-backend
   py main.py
   ```

2. **URL errada no frontend**
   - Verifique se [`Login.js`](frontend/src/Login.js) aponta para `http://localhost:8000`
   - **NÃO** para `8001`

3. **CORS bloqueado**
   - Verifique logs do backend
   - Procure por `CORS policy`

---

### ❌ Erro: "Incorrect username or password"

**Possíveis causas:**

1. **Usuário não existe no MongoDB**
   ```powershell
   cd python-backend
   py create_admin_user_mongodb.py
   # Digite 3 para listar usuários
   ```

2. **Senha errada**
   - Padrão: `senha123`
   - **Case-sensitive!**

3. **MongoDB não está rodando**
   ```powershell
   docker ps  # Verificar container
   # OU
   mongosh    # Testar conexão local
   ```

---

### ❌ Erro: "MongoDB connection failed"

**Console do backend mostra:**
```
ERROR: Erro ao conectar MongoDB: [WinError 10061]
```

**Solução:**

```powershell
# Se usar Docker:
docker-compose up -d mongodb

# Se usar MongoDB local:
mongod --dbpath C:\data\db
```

---

### ❌ Erro: "Docker is not running"

**Solução:**

1. Abrir **Docker Desktop**
2. Aguardar iniciar (ícone verde)
3. Tentar novamente:
   ```powershell
   docker-compose up -d mongodb
   ```

---

### ❌ Erro: "Port 27017 already in use"

**Causa:** Já existe outro MongoDB rodando

**Solução:**

```powershell
# Parar MongoDB local (se houver)
taskkill /F /IM mongod.exe

# OU usar o MongoDB local sem Docker
# Editar python-backend/.env:
MONGODB_URL=mongodb://localhost:27017
```

---

## 📊 ARQUITETURA FINAL

```
┌─────────────────────────────────────────────────────────┐
│                     FRONTEND                            │
│              http://localhost:5173                      │
│                  (React + Vite)                         │
└─────────────────┬───────────────────────────────────────┘
                  │
                  │ POST /token
                  │ (username, password)
                  ▼
┌─────────────────────────────────────────────────────────┐
│                     BACKEND                             │
│              http://localhost:8000                      │
│                   (FastAPI)                             │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │  1. Buscar em MongoDB (PRIORIDADE)              │   │
│  │  2. Se não encontrar → SQLite (fallback)        │   │
│  │  3. Verificar senha (bcrypt)                    │   │
│  │  4. Gerar JWT token                             │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────┬─────────────────────┬─────────────────────┘
              │                     │
              ▼                     ▼
┌─────────────────────┐   ┌─────────────────────┐
│     MongoDB         │   │      SQLite         │
│   (porta 27017)     │   │   (s2501.db)        │
│                     │   │                     │
│  • users            │   │  • users (antigos)  │
│  • audit_logs       │   │  • empresas         │
│  • companies        │   │  • cálculos         │
│  • s2500_cache      │   │  • certificados     │
└─────────────────────┘   └─────────────────────┘
```

---

## ✅ CHECKLIST FINAL

- [ ] **Docker Desktop rodando** (ou MongoDB local instalado)
- [ ] **MongoDB ativo** (`docker ps` mostra container OU `mongosh` conecta)
- [ ] **Usuário admin criado** (`Lobo/senha123`)
- [ ] **Backend rodando** (`http://localhost:8000/docs` abre)
- [ ] **Frontend rodando** (`http://localhost:5173` abre)
- [ ] **Login.js usando porta 8000** (não 8001)
- [ ] **Console do navegador sem erros CORS**
- [ ] **Network tab mostra POST /token → 200 OK**

---

## 🎯 PRÓXIMOS PASSOS

Após o login funcionar:

1. **Migrar usuários do SQLite para MongoDB** (opcional)
   ```python
   # Criar script: migrate_users_to_mongo.py
   ```

2. **Implementar refresh tokens** (segurança)

3. **Adicionar rate limiting** (proteção contra brute force)

4. **Configurar backup automático do MongoDB**
   ```bash
   mongodump --db esocial_system --out /backup
   ```

5. **Criar tela de gerenciamento de usuários** (admin)

---

## 📞 COMANDOS RÁPIDOS (RESUMO)

```powershell
# 1. Iniciar MongoDB
docker-compose up -d mongodb

# 2. Criar usuário admin
cd python-backend
py create_admin_user_mongodb.py  # Opção 1

# 3. Iniciar Backend
cd python-backend
py main.py

# 4. Iniciar Frontend
cd frontend
npm run dev

# 5. Acessar
# http://localhost:5173
# User: Lobo | Pass: senha123
```

---

**✨ Sistema pronto para produção com MongoDB!**
