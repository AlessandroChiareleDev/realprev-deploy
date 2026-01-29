# 🔐 Solução Completa - Login com MongoDB

## ✅ O que foi implementado

### 1. **Backend (FastAPI + MongoDB)**

#### 📁 Arquivos modificados:
- [`python-backend/mongodb_config.py`](python-backend/mongodb_config.py) - Adicionada coleção `USERS` e índices
- [`python-backend/main.py`](python-backend/main.py) - Autenticação híbrida MongoDB → SQLite (fallback)

#### 🔑 Funcionalidades:
- ✅ **Autenticação MongoDB prioritária** - Sistema verifica MongoDB primeiro
- ✅ **Fallback SQLite** - Mantém compatibilidade com usuários antigos
- ✅ **CORS configurado** - `allow_origins=["*"]` já estava OK
- ✅ **Hash bcrypt** - Senhas armazenadas com segurança
- ✅ **Logs de auditoria** - Todos os logins registrados no MongoDB

### 2. **Frontend (React + Vite)**

#### 📁 Arquivo modificado:
- [`frontend/src/Login.js`](frontend/src/Login.js)

#### 🔧 Correções:
- ✅ URL da API corrigida: **8001 → 8000** (porta correta do FastAPI)
- ✅ Três endpoints atualizados:
  - `/token` (login)
  - `/users/me/password` (alterar senha)

### 3. **Script de Inicialização**

#### 📁 Novo arquivo:
- [`python-backend/create_admin_user_mongodb.py`](python-backend/create_admin_user_mongodb.py)

#### 🎯 Recursos:
- ✅ Menu interativo
- ✅ Criação de usuário admin padrão (`Lobo/senha123`)
- ✅ Criação de usuário customizado
- ✅ Listagem de usuários existentes
- ✅ Atualização de senha

---

## 🚀 Como Usar (Passo a Passo)

### **Passo 1: Iniciar MongoDB**

```bash
# Se estiver usando Docker
docker-compose up -d mongo

# OU se MongoDB estiver instalado localmente
mongod
```

**Verificar se MongoDB está rodando:**
```bash
mongosh
# Deve conectar sem erros
```

---

### **Passo 2: Criar Usuário Admin**

```bash
cd python-backend
python create_admin_user_mongodb.py
```

**Escolha opção 1** para criar usuário padrão:
```
👤 Username: Lobo
🔑 Password: senha123
👑 Role: admin
```

---

### **Passo 3: Iniciar Backend**

```bash
cd python-backend
python main.py
```

**Saída esperada:**
```
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8000
MongoDB conectado com sucesso!
Índices MongoDB criados/verificados
```

**Testar API:**
```
http://localhost:8000/docs
```

---

### **Passo 4: Iniciar Frontend**

```bash
cd frontend
npm run dev
```

**Saída esperada:**
```
VITE v5.x.x ready in 500 ms
➜  Local:   http://localhost:5173/
```

---

### **Passo 5: Fazer Login**

1. Acesse: `http://localhost:5173`
2. Use as credenciais:
   - **Username:** `Lobo`
   - **Password:** `senha123`
3. Clique em **Login**

✅ **Se tudo estiver OK:** Você será redirecionado para a tela principal

❌ **Se houver erro:** Verifique o console do navegador (F12 → Console)

---

## 🔍 Diagnóstico de Problemas

### ❌ Erro: "Failed to fetch"

**Causa:** Backend não está rodando ou CORS bloqueado

**Solução:**
```bash
# Verificar se backend está ativo
curl http://localhost:8000/health

# Deve retornar: {"status":"ok","service":"eSocial API"}
```

---

### ❌ Erro: "Incorrect username or password"

**Causa:** Usuário não existe no MongoDB

**Solução:**
```bash
cd python-backend
python create_admin_user_mongodb.py
# Escolha opção 3 para listar usuários
```

---

### ❌ Erro: "Could not validate credentials"

**Causa:** Token JWT expirado ou inválido

**Solução:**
- Limpar localStorage do navegador (F12 → Application → Local Storage → Clear)
- Fazer login novamente

---

### ❌ Erro: "MongoDB connection failed"

**Causa:** MongoDB não está rodando

**Solução:**
```bash
# Docker
docker-compose up -d mongo

# OU local
mongod
```

---

## 🧪 Testar Autenticação (cURL)

### 1. **Login**
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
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

### 2. **Verificar Token**
```bash
# Copie o token da resposta acima
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

curl http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📊 Estrutura do MongoDB

### Collection: `users`

```javascript
{
  "_id": ObjectId("..."),
  "username": "Lobo",
  "hashed_password": "$2b$12$...",  // bcrypt hash
  "role": "admin",                    // admin|operador|user
  "disabled": false,
  "force_password_change": false,
  "created_at": ISODate("2026-01-25T...")
}
```

### Collection: `audit_logs`

```javascript
{
  "_id": ObjectId("..."),
  "username": "Lobo",
  "action": "login",
  "description": "Login realizado com sucesso - Perfil: admin",
  "timestamp": ISODate("2026-01-25T...")
}
```

---

## 🔄 Fluxo de Autenticação

```mermaid
sequenceDiagram
    participant F as Frontend (5173)
    participant B as Backend (8000)
    participant M as MongoDB
    participant S as SQLite (fallback)

    F->>B: POST /token (username, password)
    B->>M: Buscar usuário
    alt Usuário encontrado no MongoDB
        M-->>B: Documento do usuário
        B->>B: Verificar senha (bcrypt)
        B->>M: Gravar log de auditoria
        B-->>F: JWT token + role
    else Usuário NÃO encontrado no MongoDB
        B->>S: Buscar no SQLite (fallback)
        S-->>B: Registro do usuário
        B->>B: Verificar senha
        B->>S: Gravar log
        B-->>F: JWT token + role
    end
    F->>F: Armazenar token (localStorage)
    F->>B: Requisições com Authorization: Bearer <token>
```

---

## 🛠️ Comandos Úteis

### **Verificar usuários no MongoDB**
```bash
mongosh
use esocial_system
db.users.find().pretty()
```

### **Resetar senha de usuário**
```javascript
db.users.updateOne(
  { username: "Lobo" },
  { $set: { hashed_password: "$2b$12$..." } }  // Usar script Python
)
```

### **Criar índices manualmente**
```javascript
db.users.createIndex({ username: 1 }, { unique: true })
db.audit_logs.createIndex({ timestamp: -1 })
```

---

## 🔐 Segurança

### ✅ Boas Práticas Implementadas:
- 🔒 **Senhas com bcrypt** (12 rounds)
- 🔑 **JWT com expiração** (configurável em `config.py`)
- 📋 **Logs de auditoria** no MongoDB
- 🚫 **CORS configurado** (produção deve restringir origins)
- 🔐 **Validação de token** em todas as rotas protegidas

### ⚠️ Recomendações para Produção:
1. **Mudar SECRET_KEY** em [`config.py`](config.py)
2. **Restringir CORS:**
   ```python
   allow_origins=["https://seudominio.com"]
   ```
3. **HTTPS obrigatório**
4. **Rate limiting** no endpoint `/token`
5. **Rotação de tokens** (refresh tokens)

---

## 📚 Documentação Relacionada

- [`MONGODB_INTEGRATION.md`](../MONGODB_INTEGRATION.md) - Setup completo do MongoDB
- [`config.py`](python-backend/config.py) - Configurações JWT e ambiente
- [`mongodb_config.py`](python-backend/mongodb_config.py) - Collections e conexões

---

## 🆘 Suporte

### Problemas comuns:

| Erro | Solução |
|------|---------|
| `ModuleNotFoundError: motor` | `pip install motor pymongo` |
| `ModuleNotFoundError: passlib` | `pip install passlib[bcrypt]` |
| `Connection refused (MongoDB)` | Verificar se MongoDB está rodando |
| `CORS policy blocked` | Verificar origins no `main.py` |

---

## ✅ Checklist Final

- [ ] MongoDB rodando
- [ ] Usuário admin criado (`Lobo/senha123`)
- [ ] Backend iniciado (`http://localhost:8000`)
- [ ] Frontend iniciado (`http://localhost:5173`)
- [ ] Login funcionando
- [ ] Console do navegador sem erros
- [ ] Network tab mostra requisição POST 200 OK

---

**🎉 Sistema de login com MongoDB configurado com sucesso!**
