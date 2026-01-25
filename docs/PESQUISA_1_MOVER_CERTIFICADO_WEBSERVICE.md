# 🔍 PESQUISA 1 - Mover Certificado e WebService para Sidebar

**Data:** 25/01/2026  
**Objetivo:** Pesquisar profundamente a estrutura atual para planejar a movimentação dos componentes Certificado e Repositório WebService de dentro das tabs do S-2501 para itens independentes na sidebar.

**Regra Crítica:** ❌ NÃO QUEBRAR O S-2501

---

## 📊 RESUMO EXECUTIVO

| Aspecto | Descoberta | Risco |
|---------|------------|-------|
| Componentes autônomos | ✅ SIM - Sem props, sem estado compartilhado | 🟢 BAIXO |
| APIs independentes | ✅ SIM - Rotas próprias no backend | 🟢 NENHUM |
| Rotas existentes | ❌ NÃO existem /certificado ou /webservice | 🟢 BAIXO |
| Pode mover sem quebrar S-2501 | ✅ SIM | 🟢 BAIXO |

---

## 1. ESTRUTURA ATUAL - ARQUIVOS ENVOLVIDOS

### 1.1 Frontend

| Arquivo | Caminho | Linhas | Função |
|---------|---------|--------|--------|
| **App.js** | `frontend/src/App.js` | 277 | Define todas as rotas da aplicação |
| **DashboardLayout.js** | `frontend/src/components/DashboardLayout.js` | 384 | Sidebar com navegação |
| **MainForm.js** | `frontend/src/MainForm.js` | 5378 | Formulário S-2501 com 13 tabs |
| **CertificadoManager.js** | `frontend/src/components/CertificadoManager.js` | 304 | Gerenciador de certificados digitais |
| **ReposWebService.js** | `frontend/src/components/ReposWebService.js` | 3535 | Repositório de comunicações WebService |

### 1.2 Backend

| Arquivo | Caminho | Rotas |
|---------|---------|-------|
| **main.py** | `python-backend/main.py` | `/api/certificado/*`, `/repos-webservice/*` |

---

## 2. ANÁLISE DO MainForm.js (S-2501)

### 2.1 Imports dos Componentes (Linhas 5-6)

```javascript
import ReposWebService from './components/ReposWebService';
import CertificadoManager from './components/CertificadoManager';
```

### 2.2 Array de Tabs (Linhas 1337-1351)

```javascript
const tabs = [
    { key: 'empregador', label: 'Empregador' },
    { key: 'processo', label: 'Processo' },
    { key: 'trabalhador', label: 'Trabalhador' },
    { key: 'calculos', label: 'Cálculos de Tributos' },
    { key: 'ir', label: 'Imposto de Renda / Moléstia Grave' },
    { key: 'rra', label: 'RRA' },
    { key: 'isentos', label: 'Rendimentos Isentos' },
    { key: 'deducoes', label: 'Deduções' },
    { key: 'pensao', label: 'Pensão Alimentícia' },
    { key: 'naoRetencao', label: 'Proc. Não Retenção' },
    { key: 'dependentes', label: 'Dependentes' },
    { key: 'certificado', label: '🔐 Certificado Digital' },    // <-- TAB 12
    { key: 'repos', label: 'Repositório WebService' }           // <-- TAB 13
];
```

### 2.3 Renderização dos Componentes (Linhas 5072-5076)

```javascript
{activeTab === 'repos' && (
    <ReposWebService />
)}

{activeTab === 'certificado' && (
    <CertificadoManager />
)}
```

**🔑 DESCOBERTA CRÍTICA:** Componentes são renderizados **SEM NENHUMA PROP**!

---

## 3. ANÁLISE DOS COMPONENTES

### 3.1 CertificadoManager.js (304 linhas)

```javascript
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const CertificadoManager = () => {
    const [certificado, setCertificado] = useState(null);
    const [loading, setLoading] = useState(false);
    // ... estado totalmente interno
```

**Dependências:**
- ✅ React (useState, useEffect)
- ✅ axios
- ✅ localStorage (access_token)

**APIs Consumidas:**
- `GET http://localhost:8001/api/certificado/ativo`
- `POST http://localhost:8001/api/certificado/upload`
- `DELETE http://localhost:8001/api/certificado/{id}`

**Props Recebidas:** ❌ NENHUMA

**Estado Compartilhado com S-2501:** ❌ NENHUM

### 3.2 ReposWebService.js (3535 linhas)

```javascript
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '../App.css';

const ReposWebService = () => {
    const [records, setRecords] = useState([]);
    const [loading, setLoading] = useState(false);
    // ... estado totalmente interno
```

**Dependências:**
- ✅ React (useState, useEffect)
- ✅ axios
- ✅ App.css (estilos globais)
- ✅ localStorage (access_token)

**APIs Consumidas:**
- `GET http://localhost:8001/repos-webservice/`
- `POST http://localhost:8001/repos-webservice/`
- `PUT http://localhost:8001/repos-webservice/{id}`
- `DELETE http://localhost:8001/repos-webservice/{id}`

**Props Recebidas:** ❌ NENHUMA

**Estado Compartilhado com S-2501:** ❌ NENHUM

---

## 4. ANÁLISE DO App.js (Rotas)

### 4.1 Rotas Atuais

| Rota | Componente | Permissão RBAC |
|------|------------|----------------|
| `/login` | Login | - |
| `/register` | Register | - |
| `/` | MainForm (S-2501) | PrivateRoute |
| `/settings` | Settings | canSettings |
| `/admin` | AdminUsers | canAdmin |
| `/logs` | AuditLogs | canAdmin |
| `/tabelas` | Tabelas | canTabelas |
| `/change-password` | ChangePassword | PrivateRoute |
| `/companies` | Companies | canEdit |
| `/employees` | Employees | canEdit |
| `/wizard-s2500` | WizardS2500 | canEdit |
| `/s2501/company/:companyId/employee/:employeeId` | (Em desenvolvimento) | canEdit |

### 4.2 Rotas NÃO Existentes

❌ `/certificado` - NÃO EXISTE  
❌ `/webservice` - NÃO EXISTE  
❌ `/repos-webservice` - NÃO EXISTE  

### 4.3 Padrão de Rota Protegida

```javascript
<Route 
    path="/settings" 
    element={
        <PrivateRoute>
            <PolicyRoute permissionKey="canSettings">
                <DashboardLayout>
                    <Settings />
                </DashboardLayout>
            </PolicyRoute>
        </PrivateRoute>
    }
/>
```

---

## 5. ANÁLISE DO DashboardLayout.js (Sidebar)

### 5.1 Ícones SVG Disponíveis (Linhas 7-100)

```javascript
const Icons = {
    companies: <svg>...</svg>,
    employees: <svg>...</svg>,
    s2500: <svg>...</svg>,
    form: <svg>...</svg>,
    settings: <svg>...</svg>,
    admin: <svg>...</svg>,
    logs: <svg>...</svg>,
    chevronLeft: <svg>...</svg>,
    chevronRight: <svg>...</svg>,
    logout: <svg>...</svg>
};
```

**Ícones NÃO existentes:**
- ❌ `certificate` ou `certificado`
- ❌ `webservice` ou `repos`

### 5.2 Estrutura da Navegação (Linhas 213-280)

```javascript
<nav className="sidebar-nav">
    <div className="nav-section">
        <span className="nav-section-title">Principal</span>
    </div>
    <Link to="/companies" ...>Empresas</Link>
    <Link to="/employees" ...>Funcionários</Link>
    
    <div className="nav-section">
        <span className="nav-section-title">eSocial</span>
    </div>
    <Link to="/wizard-s2500" ...>S-2500</Link>
    <Link to="/" ...>Formulário S2501</Link>
    
    {/* Sistema (condicional por RBAC) */}
    <div className="nav-section">
        <span className="nav-section-title">Sistema</span>
    </div>
    <Link to="/settings" ...>Configurações</Link>
    <Link to="/admin" ...>Admin Usuários</Link>
    <Link to="/logs" ...>Logs de Auditoria</Link>
    <Link to="/tabelas" ...>Tabelas</Link>
</nav>
```

### 5.3 Padrão de Item de Navegação

```javascript
<Link to="/companies" className={`nav-item ${isActive('/companies')}`}>
    <span className="nav-icon">{Icons.companies}</span>
    <span className="nav-label">Empresas</span>
    <span className="nav-indicator"></span>
</Link>
```

---

## 6. ANÁLISE DO BACKEND (main.py)

### 6.1 Rotas de Certificado (Linhas 3432-3567)

```python
@app.post("/api/certificado/upload")
async def upload_certificado(file: UploadFile, senha: str, ...):
    # Upload de certificado .pfx

@app.get("/api/certificado/ativo")
async def get_certificado_ativo(...):
    # Retorna certificado ativo

@app.delete("/api/certificado/{cert_id}")
async def delete_certificado(cert_id: int, ...):
    # Remove certificado
```

### 6.2 Rotas de Repositório WebService (Linhas 1420-1515)

```python
@app.post("/repos-webservice/")
async def create_repos_webservice(...):
    # Cria novo registro

@app.get("/repos-webservice/")
async def list_repos_webservice(...):
    # Lista registros

@app.put("/repos-webservice/{id}")
async def update_repos_webservice(id: int, ...):
    # Atualiza registro

@app.delete("/repos-webservice/{id}")
async def delete_repos_webservice(id: int, ...):
    # Remove registro
```

**🔑 DESCOBERTA:** As APIs são completamente independentes do S-2501!

---

## 7. MAPA DE DEPENDÊNCIAS

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  App.js ──────────────┬──────────────────────────────────────   │
│    │                  │                                          │
│    ├─> MainForm.js ───┼──> CertificadoManager.js ──┐            │
│    │   (S-2501)       │                            │            │
│    │                  └──> ReposWebService.js ─────┤            │
│    │                                               │            │
│    └─> DashboardLayout.js                          │            │
│         (Sidebar)                                  │            │
│                                                    │            │
└────────────────────────────────────────────────────┼────────────┘
                                                     │
                                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                         BACKEND                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  main.py                                                         │
│    │                                                             │
│    ├─> /api/certificado/*  ───────> SQLite (s2501.db)           │
│    │                                                             │
│    └─> /repos-webservice/* ───────> SQLite (s2501.db)           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 8. CONCLUSÃO DA PESQUISA 1

### ✅ PONTOS POSITIVOS

1. **Componentes 100% autônomos** - Não recebem props, não compartilham estado
2. **APIs independentes** - Backend não precisa de modificação
3. **Padrão claro de rotas** - Fácil replicar para novos componentes
4. **Padrão claro de sidebar** - Fácil adicionar novos itens

### ⚠️ PONTOS DE ATENÇÃO

1. **Criar novos ícones SVG** - Não existem ícones para certificado/webservice
2. **Definir permissões RBAC** - Qual permissão usar? (canEdit? nova?)
3. **Decisão sobre tabs do S-2501** - Manter ou remover?

### 🎯 VIABILIDADE

| Critério | Status |
|----------|--------|
| Tecnicamente possível | ✅ SIM |
| Sem quebrar S-2501 | ✅ SIM |
| Complexidade | 🟢 BAIXA |
| Arquivos a modificar | 2-3 |

---

## 9. PRÓXIMOS PASSOS (PESQUISA 2)

1. **Analisar permissões RBAC** em detalhe
2. **Verificar estilos CSS** dos componentes
3. **Definir ícones SVG** apropriados
4. **Mapear exatamente as linhas** a modificar em cada arquivo

---

## 10. ARQUIVOS QUE SERÃO MODIFICADOS

| Arquivo | Modificação | Impacto no S-2501 |
|---------|-------------|-------------------|
| `App.js` | Adicionar 2 rotas + 2 imports | ❌ NENHUM |
| `DashboardLayout.js` | Adicionar 2 ícones + 2 Links | ❌ NENHUM |
| `MainForm.js` | OPCIONAL: remover tabs | ⚠️ COSMÉTICO |

---

*Documento gerado automaticamente durante pesquisa de arquitetura*  
*Projeto: Sistema eSocial S-2500/S-2501*
