# 🔐 Sistema de Usuários, Login e Permissões

> **Documento Didático** - Este MD explica de forma completa e clara todo o sistema de autenticação, usuários e controle de acesso (RBAC) implementado no projeto S2501.

---

## 📋 Índice

1. [Visão Geral do Sistema](#1-visão-geral-do-sistema)
2. [Modelo de Dados - Usuário](#2-modelo-de-dados---usuário)
3. [Fluxo de Autenticação (Login)](#3-fluxo-de-autenticação-login)
4. [Token JWT - Estrutura e Uso](#4-token-jwt---estrutura-e-uso)
5. [Sistema de Roles (Papéis)](#5-sistema-de-roles-papéis)
6. [Sistema RBAC - Permissões](#6-sistema-rbac---permissões)
7. [Endpoints da API de Usuários](#7-endpoints-da-api-de-usuários)
8. [Componentes Frontend](#8-componentes-frontend)
9. [Fluxo de Troca de Senha](#9-fluxo-de-troca-de-senha)
10. [Logs de Auditoria](#10-logs-de-auditoria)
11. [Proteções e Regras de Negócio](#11-proteções-e-regras-de-negócio)
12. [Como Implementar em Outro Sistema](#12-como-implementar-em-outro-sistema)

---

## 1. Visão Geral do Sistema

O sistema de autenticação utiliza:

| Tecnologia | Propósito |
|------------|-----------|
| **OAuth2 + JWT** | Protocolo de autenticação com tokens |
| **bcrypt** | Hash seguro de senhas |
| **RBAC** | Controle de acesso baseado em papéis |
| **SQLite** | Armazenamento de usuários |

### Diagrama de Fluxo

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   FRONTEND  │ ───▶ │   BACKEND   │ ───▶ │   DATABASE  │
│   (React)   │ ◀─── │   (FastAPI) │ ◀─── │   (SQLite)  │
└─────────────┘      └─────────────┘      └─────────────┘
       │                    │
       │  POST /token       │  Verifica credenciais
       │  (username+senha)  │  Gera JWT com role
       │                    │
       │  ◀── JWT Token ──  │
       │                    │
       │  GET /api/*        │
       │  Authorization:    │  Valida JWT
       │  Bearer <token>    │  Extrai role
       │                    │  Verifica permissão
```

---

## 2. Modelo de Dados - Usuário

### Tabela `users` (Backend - SQLAlchemy)

```python
# Arquivo: python-backend/models.py

import enum

class RoleEnum(enum.Enum):
    admin = "admin"
    operador = "operador"
    consulta = "consulta"
    user = "user"

class User(database.Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)  # Login único
    hashed_password = Column(String)                     # Senha com bcrypt
    role = Column(Enum(RoleEnum), default=RoleEnum.user) # Papel do usuário
    disabled = Column(Boolean, default=False)            # Usuário desativado?
    force_password_change = Column(Boolean, default=False) # Forçar troca de senha?
```

### Campos Explicados

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | Integer | Identificador único auto-incremento |
| `username` | String | Nome de login (único no sistema) |
| `hashed_password` | String | Senha criptografada com bcrypt |
| `role` | Enum | Papel: admin, operador, consulta, user |
| `disabled` | Boolean | Se `true`, usuário não consegue logar |
| `force_password_change` | Boolean | Se `true`, força troca de senha no próximo login |

---

## 3. Fluxo de Autenticação (Login)

### 3.1 Endpoint de Login

```python
# Arquivo: python-backend/main.py

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    db: Session = Depends(get_db), 
    form_data: OAuth2PasswordRequestForm = Depends()
):
    # 1. Busca usuário pelo username
    user = get_user(db, form_data.username)
    
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    # 2. Verifica a senha usando bcrypt
    password_valid = verify_password(form_data.password, user.hashed_password)
    
    if not password_valid:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    # 3. Registra log de login
    log_entry = models.UserLog(
        username=user.username, 
        action="login",
        description=f"Login realizado com sucesso - Perfil: {user.role.value}"
    )
    db.add(log_entry)
    db.commit()

    # 4. Cria o token JWT com username e role
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value},
        expires_delta=timedelta(minutes=1440)  # 24 horas
    )
    
    # 5. Retorna token + flag de troca de senha
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "force_password_change": user.force_password_change
    }
```

### 3.2 Frontend - Tela de Login

```javascript
// Arquivo: frontend/src/Login.js

const handleSubmit = async (e) => {
    e.preventDefault();

    // 1. Monta dados no formato OAuth2 (form-urlencoded)
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);

    // 2. Envia para o backend
    const response = await fetch('http://127.0.0.1:8001/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
    });

    if (!response.ok) {
        throw new Error('Login failed!');
    }

    const data = await response.json();
    
    // 3. Armazena token no localStorage
    localStorage.setItem('access_token', data.access_token);
    
    // 4. Verifica se precisa trocar senha
    if (data.force_password_change) {
        localStorage.setItem('force_password_change', 'true');
    }
    
    // 5. Redireciona para página principal
    navigate('/');
};
```

---

## 4. Token JWT - Estrutura e Uso

### 4.1 Criação do Token (Backend)

```python
# Configurações JWT
SECRET_KEY = "a_very_secret_key_that_should_be_in_env_var"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 horas

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    
    # Define expiração
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    
    # Codifica o token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

### 4.2 Estrutura do Payload JWT

```json
{
    "sub": "Xande",           // Username (subject)
    "role": "admin",          // Papel do usuário
    "exp": 1735862400         // Timestamp de expiração
}
```

### 4.3 Decodificação no Frontend

```javascript
// Arquivo: frontend/src/utils/rbac.js

export const decodeJwtRole = () => {
    try {
        const token = localStorage.getItem('access_token');
        if (!token) return null;
        
        // JWT tem 3 partes separadas por ponto: header.payload.signature
        const parts = token.split('.');
        if (parts.length !== 3) return null;
        
        // Decodifica o payload (base64)
        const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
        const jsonPayload = decodeURIComponent(
            atob(base64)
                .split('')
                .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
                .join('')
        );
        
        const payload = JSON.parse(jsonPayload);
        return payload.role || null;
        
    } catch {
        return null;
    }
};
```

### 4.4 Uso em Requisições Autenticadas

```javascript
// Todas as requisições devem incluir o header Authorization
const response = await axios.get('http://localhost:8001/api/data', {
    headers: {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
    }
});
```

---

## 5. Sistema de Roles (Papéis)

### 5.1 Definição dos Papéis

| Role | Código | Descrição |
|------|--------|-----------|
| **admin** | `admin` | Administrador com acesso total |
| **operador** | `operador` | Pode operar o sistema, sem excluir |
| **consulta** | `consulta` | Apenas visualização (read-only) |
| **user** | `user` | Usuário padrão com permissões básicas |

### 5.2 Backend - Enum de Roles

```python
# Arquivo: python-backend/models.py

import enum

class RoleEnum(enum.Enum):
    admin = "admin"
    operador = "operador"
    consulta = "consulta"
    user = "user"
```

### 5.3 Frontend - Constantes de Roles

```javascript
// Arquivo: frontend/src/utils/rbac.js

export const ROLES = {
    ADMIN: 'admin',
    OPERADOR: 'operador',
    CONSULTA: 'consulta',
    USER: 'user'
};
```

---

## 6. Sistema RBAC - Permissões

### 6.1 Definição das Permissões

```javascript
// Arquivo: frontend/src/utils/rbac.js

export const PERMISSIONS = {
    CAN_SAVE: 'canSave',           // Pode salvar dados
    CAN_EDIT: 'canEdit',           // Pode editar campos
    CAN_CONSULT: 'canConsult',     // Pode consultar dados
    CAN_DELETE: 'canDelete',       // Pode excluir registros
    CAN_CALCULATE: 'canCalculate', // Pode executar cálculos
    CAN_SETTINGS: 'canSettings',   // Pode acessar configurações
    CAN_ADMIN: 'canAdmin'          // Pode administrar usuários
};
```

### 6.2 Matriz de Permissões por Role

```javascript
export const DEFAULT_POLICY = {
    admin: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: true,      // ✅ Único que pode excluir
        canCalculate: true,
        canSettings: true,    // ✅ Único que acessa configurações
        canAdmin: true        // ✅ Único que administra usuários
    },
    operador: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: false,     // ❌ Não pode excluir
        canCalculate: true,
        canSettings: false,   // ❌ Sem acesso a configurações
        canAdmin: false       // ❌ Sem acesso a admin
    },
    consulta: {
        canSave: false,       // ❌ Apenas leitura
        canEdit: false,       // ❌ Apenas leitura
        canConsult: true,     // ✅ Pode consultar
        canDelete: false,
        canCalculate: false,  // ❌ Não pode calcular
        canSettings: false,
        canAdmin: false
    },
    user: {
        canSave: true,
        canEdit: true,
        canConsult: true,
        canDelete: false,     // ❌ Não pode excluir
        canCalculate: true,
        canSettings: false,
        canAdmin: false
    }
};
```

### 6.3 Tabela Visual de Permissões

| Permissão | Admin | Operador | Consulta | User |
|-----------|:-----:|:--------:|:--------:|:----:|
| Salvar | ✅ | ✅ | ❌ | ✅ |
| Editar | ✅ | ✅ | ❌ | ✅ |
| Consultar | ✅ | ✅ | ✅ | ✅ |
| Excluir | ✅ | ❌ | ❌ | ❌ |
| Calcular | ✅ | ✅ | ❌ | ✅ |
| Configurações | ✅ | ❌ | ❌ | ❌ |
| Admin Usuários | ✅ | ❌ | ❌ | ❌ |

### 6.4 Funções Auxiliares RBAC

```javascript
// Obter permissões para um role
export const getPermissionsForRole = (role) => {
    const policy = getRbacPolicy();
    return policy[role] || policy[ROLES.USER];
};

// Verificar se usuário tem permissão específica
export const hasPermission = (permission, role = null) => {
    const userRole = role || decodeJwtRole() || ROLES.USER;
    const perms = getPermissionsForRole(userRole);
    return !!perms[permission];
};
```

### 6.5 Uso no Frontend - Condicionais

```jsx
// Exemplo no MainForm.js
const userRole = decodeJwtRole() || 'user';
const perms = policy[userRole];

// Renderização condicional de botões
<div className="form-buttons">
    {perms.canSave && (
        <button onClick={handleSave} className="gradient-button">
            💾 Salvar
        </button>
    )}
    
    {perms.canCalculate && (
        <button onClick={handleCalculate} className="gradient-button">
            🧮 Calcular
        </button>
    )}
    
    {perms.canDelete && (
        <button onClick={handleDelete} className="gradient-button-danger">
            🗑️ Excluir
        </button>
    )}
</div>
```

---

## 7. Endpoints da API de Usuários

### 7.1 Resumo dos Endpoints

| Método | Endpoint | Permissão | Descrição |
|--------|----------|-----------|-----------|
| POST | `/token` | Público | Login - retorna JWT |
| POST | `/register` | Público | Auto-registro (role=user) |
| POST | `/users` | Admin | Criar usuário com role |
| GET | `/users/` | Admin | Listar todos usuários |
| GET | `/users/me/` | Autenticado | Dados do usuário logado |
| PUT | `/users/{id}` | Admin | Atualizar usuário |
| DELETE | `/users/{id}` | Admin | Excluir usuário |
| PUT | `/users/me/password` | Autenticado | Alterar própria senha |

### 7.2 Criar Usuário (Admin)

```python
@app.post("/users", response_model=schemas.User)
async def create_user_with_role(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    # Verifica se username já existe
    existing = get_user(db, user_data.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Cria hash da senha
    hashed_password = get_password_hash(user_data.password)
    
    # Cria usuário com role especificado
    db_user = models.User(
        username=user_data.username, 
        hashed_password=hashed_password, 
        role=user_data.role, 
        force_password_change=True  # Força troca na primeira vez
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

### 7.3 Verificação de Role no Backend

```python
def get_current_user_with_role(required_roles: List[models.RoleEnum]):
    """
    Decorator que verifica se o usuário tem um dos roles permitidos
    """
    async def role_checker(current_user: models.User = Depends(check_password_change_required)):
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted",
            )
        return current_user
    return role_checker

# Uso:
@app.get("/users/")
async def list_users(
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    # Só admin pode acessar
    ...
```

---

## 8. Componentes Frontend

### 8.1 Login.js - Tela de Login

**Localização:** `frontend/src/Login.js`

**Funcionalidades:**
- Formulário de login (username + senha)
- Envio para `/token` em formato `x-www-form-urlencoded`
- Armazenamento do token no `localStorage`
- Detecção de `force_password_change`
- Ativação de fullscreen após login
- Seção de troca de senha integrada

### 8.2 AdminUsers.js - Administração de Usuários

**Localização:** `frontend/src/components/AdminUsers.js`

**Funcionalidades:**
- Listar todos os usuários
- Criar novo usuário com role escolhido
- Editar usuário (username, role, reset senha)
- Excluir usuário (não-admin)
- Proteção contra alteração de admins

```jsx
// Proteção contra edição de admins
const handleEdit = (user) => {
    if (user.role === 'admin') {
        setMessage('Usuários administradores não podem ser alterados.');
        return;
    }
    // ... continua edição
};
```

### 8.3 DashboardLayout.js - Menu com RBAC

**Localização:** `frontend/src/components/DashboardLayout.js`

**Funcionalidades:**
- Sidebar com navegação
- Exibição do username logado
- Botões condicionais baseados em permissões
- Logout (limpa localStorage)

---

## 9. Fluxo de Troca de Senha

### 9.1 Troca Forçada (Primeiro Login)

```
1. Admin cria usuário com force_password_change=true
2. Usuário faz login
3. Backend retorna { force_password_change: true }
4. Frontend armazena flag no localStorage
5. App.js detecta flag e redireciona para /change-password
6. Usuário troca senha
7. Backend define force_password_change=false
8. Usuário pode acessar o sistema
```

### 9.2 Troca Voluntária

```javascript
// Endpoint: PUT /users/me/password

// Request Body:
{
    "old_password": "senha_atual",
    "new_password": "nova_senha"
}

// Validações:
// - Senha atual deve estar correta
// - Nova senha não pode ser igual à atual
```

### 9.3 Backend - Troca de Senha

```python
@app.put("/users/me/password")
async def change_password(
    password_data: schemas.PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    # 1. Verifica senha atual
    if not verify_password(password_data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Senha atual incorreta")
    
    # 2. Verifica se nova é diferente
    if password_data.old_password == password_data.new_password:
        raise HTTPException(status_code=400, detail="Nova senha não pode ser igual à antiga")
    
    # 3. Atualiza senha
    current_user.hashed_password = get_password_hash(password_data.new_password)
    current_user.force_password_change = False
    db.commit()
    
    return {"message": "Password changed successfully"}
```

---

## 10. Logs de Auditoria

### 10.1 Modelo UserLog

```python
class UserLog(database.Base):
    __tablename__ = "user_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)           # Quem fez a ação
    timestamp = Column(DateTime, default=get_brazil_time)  # Quando
    action = Column(String)                         # Tipo: login, edit, delete
    description = Column(String, nullable=True)     # Detalhes da ação
    is_permanent = Column(Boolean, default=False)   # Se true, não pode deletar
```

### 10.2 Ações Logadas

| Ação | Descrição |
|------|-----------|
| `login` | Login realizado com sucesso |
| `edit` | Edição de usuário/dados |
| `delete` | Exclusão de registros |
| `create` | Criação de registros |
| `calculate` | Execução de cálculos |

### 10.3 Exemplo de Log

```python
log_entry = models.UserLog(
    username=current_user.username,
    action="edit",
    description=f"Usuário '{user.username}' atualizado. Alterações: {changes_desc}"
)
db.add(log_entry)
db.commit()
```

---

## 11. Proteções e Regras de Negócio

### 11.1 Proteções Implementadas

| Proteção | Descrição |
|----------|-----------|
| **Hash bcrypt** | Senhas nunca são armazenadas em texto |
| **JWT expiração** | Tokens expiram em 24h |
| **Admin imutável** | Admins não podem ser editados/excluídos |
| **Role no token** | Role é verificado a cada requisição |
| **Força troca senha** | Novos usuários devem trocar senha |

### 11.2 Backend - Proteção de Admins

```python
@app.put("/users/{user_id}")
async def update_user(...):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    
    # Proteção: não permitir alteração de admins
    if user.role == models.RoleEnum.admin:
        raise HTTPException(
            status_code=403, 
            detail="Usuários administradores não podem ser alterados"
        )
    # ... continua
```

### 11.3 Frontend - Guard de Rotas

```jsx
// Arquivo: frontend/src/App.js

// Rota privada - requer autenticação
function PrivateRoute({ children }) {
    const token = localStorage.getItem('access_token');
    const forceChange = localStorage.getItem('force_password_change');
    
    if (!token) {
        return <Navigate to="/login" replace />;
    }
    
    if (forceChange === 'true' && window.location.pathname !== '/change-password') {
        return <Navigate to="/change-password" replace />;
    }
    
    return children;
}

// Rota com verificação de permissão
function PolicyRoute({ children, permission }) {
    const role = decodeJwtRole();
    const perms = policy[role] || policy.user;
    
    if (permission && !perms[permission]) {
        return <Navigate to="/" replace />;
    }
    
    return children;
}
```

---

## 12. Como Implementar em Outro Sistema

### 12.1 Checklist de Implementação

```
□ Backend
  □ Criar modelo User com campos: id, username, hashed_password, role, disabled
  □ Implementar endpoint /token com OAuth2PasswordRequestForm
  □ Usar bcrypt para hash de senhas
  □ Gerar JWT com sub (username) e role no payload
  □ Criar middleware de verificação de token
  □ Criar decorator de verificação de roles

□ Frontend
  □ Criar tela de Login com form-urlencoded
  □ Armazenar token no localStorage
  □ Decodificar JWT para extrair role
  □ Criar matriz de permissões (RBAC policy)
  □ Implementar guards de rotas (PrivateRoute, PolicyRoute)
  □ Condicionar botões/ações baseado em permissões

□ Segurança
  □ Usar HTTPS em produção
  □ Mover SECRET_KEY para variável de ambiente
  □ Implementar refresh token (opcional)
  □ Adicionar rate limiting no login
```

### 12.2 Exemplo Mínimo - Backend FastAPI

```python
# Instalações necessárias:
# pip install fastapi uvicorn python-jose passlib bcrypt sqlalchemy

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

app = FastAPI()
pwd_context = CryptContext(schemes=["bcrypt"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

SECRET_KEY = "sua-chave-secreta"
ALGORITHM = "HS256"

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Buscar usuário no banco
    # 2. Verificar senha: pwd_context.verify(senha, hash)
    # 3. Criar token: jwt.encode({"sub": user, "role": role}, SECRET_KEY)
    # 4. Retornar token
    pass

def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload
```

### 12.3 Exemplo Mínimo - Frontend React

```jsx
// Login
const login = async (username, password) => {
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);
    
    const res = await fetch('/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData
    });
    
    const data = await res.json();
    localStorage.setItem('access_token', data.access_token);
};

// Decodificar role
const getRole = () => {
    const token = localStorage.getItem('access_token');
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.role;
};

// Requisição autenticada
const fetchData = async () => {
    return fetch('/api/data', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
    });
};
```

---

## 📌 Resumo Final

| Aspecto | Implementação |
|---------|---------------|
| **Autenticação** | OAuth2 + JWT |
| **Senhas** | bcrypt hash |
| **Roles** | admin, operador, consulta, user |
| **Permissões** | 7 permissões granulares (RBAC) |
| **Storage** | localStorage (access_token) |
| **Proteção** | Admins imutáveis, logs de auditoria |
| **Validade Token** | 24 horas |

---

*Documento didático para implementação de sistema de usuários e permissões*
*Sistema S2501 - Janeiro/2026*
