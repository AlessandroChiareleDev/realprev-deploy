# 🔍 PESQUISA 2 - Detalhes de Implementação

**Data:** 25/01/2026  
**Objetivo:** Mapear exatamente o que precisa ser modificado para mover Certificado e WebService para sidebar.

---

## 1. PERMISSÕES RBAC

### 1.1 Permissões Disponíveis (rbac.js)

```javascript
export const PERMISSIONS = {
  CAN_SAVE: 'canSave',
  CAN_EDIT: 'canEdit',
  CAN_CONSULT: 'canConsult',
  CAN_DELETE: 'canDelete',
  CAN_CALCULATE: 'canCalculate',
  CAN_SETTINGS: 'canSettings',
  CAN_ADMIN: 'canAdmin',
  CAN_TABELAS: 'canTabelas'
};
```

### 1.2 Permissões por Role

| Role | canSave | canEdit | canConsult | canDelete | canCalculate | canSettings | canAdmin | canTabelas |
|------|---------|---------|------------|-----------|--------------|-------------|----------|------------|
| admin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| operador | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| consulta | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| user | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |

### 1.3 Recomendação de Permissão

**Opção 1 - Usar `canSettings`:**
- Somente admin teria acesso
- Faz sentido para certificado (é configuração de sistema)

**Opção 2 - Usar `canAdmin`:**
- Somente admin teria acesso
- Mais restritivo

**Opção 3 - Usar `canEdit`:**
- Admin, operador e user teriam acesso
- Mantém compatibilidade com acesso atual (qualquer logado pode acessar)

**🎯 RECOMENDAÇÃO: Usar `canSettings` para Certificado e `canEdit` para WebService**

---

## 2. ÍCONES SVG A CRIAR

### 2.1 Ícone para Certificado (🔐)

```javascript
certificate: (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
    <circle cx="12" cy="16" r="1"/>
  </svg>
),
```

### 2.2 Ícone para WebService (🌐)

```javascript
webservice: (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="10"/>
    <line x1="2" y1="12" x2="22" y2="12"/>
    <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
  </svg>
),
```

---

## 3. MAPEAMENTO EXATO DE MODIFICAÇÕES

### 3.1 DashboardLayout.js - ÍCONES (Linha ~50)

**Localização:** Após o ícone `logs` (linha 65)

**Adicionar:**
```javascript
  certificate: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
      <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      <circle cx="12" cy="16" r="1"/>
    </svg>
  ),
  webservice: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <line x1="2" y1="12" x2="22" y2="12"/>
      <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
    </svg>
  ),
```

### 3.2 DashboardLayout.js - NAVEGAÇÃO (Linhas 237-241)

**Localização:** Após o link do Formulário S2501 (linha 241)

**Código atual (linhas 237-242):**
```javascript
          <Link to="/" className={`nav-item ${isActive('/')}`}>
            <span className="nav-icon">{Icons.form}</span>
            <span className="nav-label">Formulário S2501</span>
            <span className="nav-indicator"></span>
          </Link>
          
          {(() => {
```

**Adicionar ANTES do `{(() => {`:**
```javascript
          <Link to="/certificado" className={`nav-item ${isActive('/certificado')}`}>
            <span className="nav-icon">{Icons.certificate}</span>
            <span className="nav-label">Certificado Digital</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/webservice" className={`nav-item ${isActive('/webservice')}`}>
            <span className="nav-icon">{Icons.webservice}</span>
            <span className="nav-label">Repositório WebService</span>
            <span className="nav-indicator"></span>
          </Link>
```

### 3.3 App.js - IMPORTS (Linhas 1-22)

**Localização:** Após os imports existentes (linha 21)

**Adicionar:**
```javascript
import CertificadoManager from './components/CertificadoManager';
import ReposWebService from './components/ReposWebService';
```

### 3.4 App.js - ROTAS (Após linha 214)

**Localização:** Antes do `{/* Redirect any other path */}` (linha 268)

**Adicionar:**
```javascript
          <Route 
            path="/certificado" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canSettings">
                  <DashboardLayout>
                    <CertificadoManager />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/webservice" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <ReposWebService />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
```

---

## 4. RESUMO DAS MODIFICAÇÕES

### 4.1 Arquivos a Modificar

| Arquivo | Linhas | Tipo de Modificação |
|---------|--------|---------------------|
| DashboardLayout.js | ~65 | Adicionar 2 ícones SVG |
| DashboardLayout.js | ~242 | Adicionar 2 Links na sidebar |
| App.js | ~21 | Adicionar 2 imports |
| App.js | ~268 | Adicionar 2 rotas |

### 4.2 Arquivos que NÃO Serão Modificados

| Arquivo | Razão |
|---------|-------|
| MainForm.js | OPÇÃO A: Manter tabs (duplicado, seguro) |
| CertificadoManager.js | Já funciona standalone |
| ReposWebService.js | Já funciona standalone |
| main.py (backend) | APIs não mudam |
| rbac.js | Permissões existentes são suficientes |

---

## 5. DECISÕES PENDENTES

### ❓ Questão 1: Manter tabs no S-2501?

| Opção | Prós | Contras |
|-------|------|---------|
| **A: Manter** | Zero risco de quebrar | Duplicação de acesso |
| **B: Remover** | Interface mais limpa | Mexe no S-2501 |

### ❓ Questão 2: Onde colocar na sidebar?

| Opção | Descrição |
|-------|-----------|
| **A: Seção eSocial** | Junto com S-2500 e S-2501 (recomendado) |
| **B: Nova seção "Infraestrutura"** | Separado, mais organizado |
| **C: Seção Sistema** | Junto com Settings e Admin |

### ❓ Questão 3: Qual permissão para cada um?

| Componente | Permissão Recomendada | Razão |
|------------|----------------------|-------|
| Certificado | `canSettings` | É configuração de sistema |
| WebService | `canEdit` | Qualquer usuário precisa ver histórico |

---

## 6. ORDEM DE EXECUÇÃO

```
PASSO 1: Adicionar ícones SVG em DashboardLayout.js
         └── Risco: ZERO (só adiciona código)

PASSO 2: Adicionar imports em App.js
         └── Risco: ZERO (só adiciona imports)

PASSO 3: Adicionar rotas em App.js
         └── Risco: BAIXO (rotas novas, não mexe nas existentes)

PASSO 4: Adicionar Links na sidebar em DashboardLayout.js
         └── Risco: ZERO (só adiciona elementos)

PASSO 5 (OPCIONAL): Remover tabs do MainForm.js
         └── Risco: BAIXO (cosmético, mas mexe no S-2501)
```

---

## 7. TESTE DE VALIDAÇÃO

Após implementar, verificar:

1. [ ] Sidebar mostra novos itens
2. [ ] Clicar em "Certificado Digital" abre CertificadoManager
3. [ ] Clicar em "Repositório WebService" abre ReposWebService
4. [ ] Upload de certificado funciona na nova rota
5. [ ] CRUD de WebService funciona na nova rota
6. [ ] S-2501 continua funcionando normalmente
7. [ ] Tabs do S-2501 continuam funcionando (se mantidas)

---

## 8. CÓDIGO COMPLETO PRONTO PARA IMPLEMENTAR

### 8.1 DashboardLayout.js - Ícones (inserir após linha 65)

```javascript
  certificate: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
      <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      <circle cx="12" cy="16" r="1"/>
    </svg>
  ),
  webservice: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <line x1="2" y1="12" x2="22" y2="12"/>
      <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
    </svg>
  ),
```

### 8.2 DashboardLayout.js - Links (inserir após linha 241)

```javascript
          <Link to="/certificado" className={`nav-item ${isActive('/certificado')}`}>
            <span className="nav-icon">{Icons.certificate}</span>
            <span className="nav-label">Certificado Digital</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/webservice" className={`nav-item ${isActive('/webservice')}`}>
            <span className="nav-icon">{Icons.webservice}</span>
            <span className="nav-label">Repositório WebService</span>
            <span className="nav-indicator"></span>
          </Link>
```

### 8.3 App.js - Imports (inserir após linha 21)

```javascript
import CertificadoManager from './components/CertificadoManager';
import ReposWebService from './components/ReposWebService';
```

### 8.4 App.js - Rotas (inserir antes da linha 268)

```javascript
          <Route 
            path="/certificado" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canSettings">
                  <DashboardLayout>
                    <CertificadoManager />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/webservice" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <ReposWebService />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
```

---

*Documento gerado durante Pesquisa 2*  
*Projeto: Sistema eSocial S-2500/S-2501*
