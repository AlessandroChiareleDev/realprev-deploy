# 💾 Sistema de Auto-Save e Carregamento de Drafts - S-2500

## 📋 Índice
- [Visão Geral](#visão-geral)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Como Usar](#como-usar)
- [Endpoints API](#endpoints-api)
- [Componentes React](#componentes-react)
- [Testes](#testes)
- [FAQ](#faq)

---

## 🎯 Visão Geral

Sistema completo para:
- ✅ **Auto-save periódico** dos dados do formulário S-2500
- ✅ **Detecção automática** de drafts existentes ao preencher CPF
- ✅ **Modal de confirmação** para carregar draft encontrado
- ✅ **Indicadores visuais** do status de salvamento
- ✅ **Isolamento por empresa** (segurança)

### Arquivos Criados

```
frontend/
├── src/
│   ├── hooks/
│   │   └── useAutoSave.js          # Hook customizado para auto-save
│   ├── components/
│   │   ├── LoadDraftModal.js       # Modal de confirmação
│   │   ├── LoadDraftModal.css      
│   │   ├── AutoSaveIndicator.js    # Badge de status
│   │   └── AutoSaveIndicator.css
│   └── examples/
│       └── MainForm_AutoSave_Example.js  # Exemplo de integração

python-backend/
└── main.py                          # Novo endpoint: GET /api/s2500/draft/by-cpf/{cpf}

docs/
└── DRAFT_AUTOSAVE_S2500.md         # Documentação técnica
```

---

## 🔧 Instalação

### 1. Frontend

Não há dependências adicionais! Os arquivos usam apenas React e axios (já instalados).

```bash
# Navegue até o frontend
cd frontend

# Os arquivos já estão criados em:
# - src/hooks/useAutoSave.js
# - src/components/LoadDraftModal.js
# - src/components/AutoSaveIndicator.js
```

### 2. Backend

O novo endpoint já foi adicionado ao `main.py`. Reinicie o backend:

```bash
cd python-backend
python main.py
```

---

## ⚙️ Configuração

### 1. Ajustar Intervalo de Auto-Save

No seu componente MainForm.js, altere o intervalo (em milissegundos):

```javascript
// Auto-save a cada 30 segundos (padrão)
useAutoSave(formData, companyId, employeeId, 30000);

// Exemplos:
// 15 segundos: 15000
// 1 minuto: 60000
// Desabilitar: 0
```

### 2. Configurar MongoDB

Certifique-se de que a coleção `s2500_drafts` existe:

```javascript
// MongoDB Atlas ou local
use esocial_db

db.createCollection("s2500_drafts")

// Criar índices para performance
db.s2500_drafts.createIndex({ "company_id": 1, "cpfTrab": 1 })
db.s2500_drafts.createIndex({ "updatedAt": -1 })
```

---

## 🚀 Como Usar

### Passo 1: Importar os Hooks e Componentes

No seu `MainForm.js`:

```javascript
import { useAutoSave, useDraftSearch } from './hooks/useAutoSave';
import LoadDraftModal from './components/LoadDraftModal';
import AutoSaveIndicator from './components/AutoSaveIndicator';
```

### Passo 2: Adicionar Estados

```javascript
const [showLoadDraftModal, setShowLoadDraftModal] = useState(false);
const [foundDraft, setFoundDraft] = useState(null);
const [lastSearchedCPF, setLastSearchedCPF] = useState(null);
```

### Passo 3: Configurar Hooks

```javascript
// Auto-save
const { 
    isSaving, 
    lastSaved, 
    saveError, 
    saveDraft, 
    hasUnsavedChanges 
} = useAutoSave(formData, companyId, employeeId, 30000);

// Busca de drafts
const { 
    searchDraftByCPF, 
    isSearching 
} = useDraftSearch(companyId);
```

### Passo 4: Handler do CPF

```javascript
const handleCPFChange = async (e) => {
    const cpf = e.target.value;
    
    setFormData(prev => ({
        ...prev,
        ideTrab: { ...prev.ideTrab, cpfTrab: cpf }
    }));
    
    const cpfClean = cpf.replace(/\D/g, '');
    
    if (cpfClean.length === 11 && cpfClean !== lastSearchedCPF) {
        setLastSearchedCPF(cpfClean);
        
        const result = await searchDraftByCPF(cpf);
        
        if (result.success && result.drafts.length > 0) {
            setFoundDraft(result.drafts[0]);
            setShowLoadDraftModal(true);
        }
    }
};
```

### Passo 5: Adicionar Componentes ao JSX

```javascript
return (
    <div className="main-form-container">
        {/* Indicador de status (canto superior direito) */}
        <AutoSaveIndicator
            isSaving={isSaving}
            lastSaved={lastSaved}
            hasUnsavedChanges={hasUnsavedChanges}
            saveError={saveError}
        />
        
        {/* Modal de carregamento */}
        {showLoadDraftModal && foundDraft && (
            <LoadDraftModal
                draft={foundDraft}
                onConfirm={() => {
                    setFormData(foundDraft.formData);
                    setShowLoadDraftModal(false);
                }}
                onCancel={() => setShowLoadDraftModal(false)}
                onClose={() => setShowLoadDraftModal(false)}
            />
        )}
        
        {/* Seu formulário aqui */}
        <input
            name="cpfTrab"
            value={formData.ideTrab.cpfTrab}
            onChange={handleCPFChange}
            disabled={isSearching}
        />
    </div>
);
```

### Exemplo Completo

Veja o arquivo completo em:
```
frontend/src/examples/MainForm_AutoSave_Example.js
```

---

## 🌐 Endpoints API

### 1. **POST /api/s2500/draft**
Salva/atualiza um draft (já existia, sem mudanças)

**Request:**
```json
{
  "company_id": 1,
  "employee_id": 123,
  "formData": { /* dados do formulário */ },
  "status": "draft"
}
```

**Response:**
```json
{
  "success": true,
  "draft_id": "507f1f77bcf86cd799439011"
}
```

### 2. **GET /api/s2500/drafts**
Lista múltiplos drafts (já existia)

**Query Params:**
- `company_id` (opcional)
- `cpf` (opcional)

**Response:**
```json
{
  "drafts": [
    {
      "id": "507f1f77bcf86cd799439011",
      "cpfTrab": "12345678901",
      "formData": { /* ... */ },
      "updatedAt": "2026-02-09T10:30:00Z"
    }
  ],
  "total": 1
}
```

### 3. **GET /api/s2500/draft/by-cpf/{cpf}** ⭐ NOVO

Busca o draft **mais recente** de um CPF específico (otimizado)

**URL:**
```
GET /api/s2500/draft/by-cpf/12345678901?company_id=1
```

**Query Params:**
- `company_id` (obrigatório): ID da empresa

**Response (encontrado):**
```json
{
  "found": true,
  "draft": {
    "id": "507f1f77bcf86cd799439011",
    "cpfTrab": "12345678901",
    "nrProcTrab": "00007551020255080128",
    "formData": { /* todos os dados */ },
    "status": "draft",
    "updatedAt": "2026-02-09T10:30:00Z",
    "periodos": 12
  }
}
```

**Response (não encontrado):**
```json
{
  "found": false,
  "draft": null
}
```

**Erros:**
- `400`: CPF inválido (não tem 11 dígitos)
- `500`: MongoDB indisponível

---

## 🧩 Componentes React

### 1. **useAutoSave** (Hook)

```javascript
const { 
    isSaving,        // boolean - está salvando agora?
    lastSaved,       // Date - última vez que salvou
    savedDraftId,    // string - ID do draft salvo
    saveError,       // string - mensagem de erro
    saveDraft,       // function - salvar manualmente
    hasUnsavedChanges // boolean - há mudanças não salvas?
} = useAutoSave(formData, companyId, employeeId, 30000);
```

**Parâmetros:**
- `formData`: Dados do formulário
- `companyId`: ID da empresa
- `employeeId`: ID do funcionário
- `autoSaveInterval`: Intervalo em ms (0 = desabilitado)

### 2. **useDraftSearch** (Hook)

```javascript
const { 
    searchDraftByCPF,  // function - buscar por CPF
    foundDrafts,       // array - drafts encontrados
    isSearching,       // boolean - está buscando?
    searchError,       // string - erro da busca
    clearFoundDrafts   // function - limpar resultados
} = useDraftSearch(companyId);
```

### 3. **LoadDraftModal** (Componente)

```javascript
<LoadDraftModal
    draft={foundDraft}           // objeto do draft
    onConfirm={() => { }}        // callback ao confirmar
    onCancel={() => { }}         // callback ao cancelar
    onClose={() => { }}          // callback ao fechar
/>
```

### 4. **AutoSaveIndicator** (Componente)

```javascript
<AutoSaveIndicator
    isSaving={false}            // boolean
    lastSaved={new Date()}      // Date
    hasUnsavedChanges={false}   // boolean
    saveError={null}            // string
/>
```

---

## 🧪 Testes

### Teste 1: Auto-Save Funciona

1. Abra o formulário S-2500
2. Preencha alguns campos
3. Aguarde 30 segundos
4. Veja o badge "✅ Salvo há X segundos" no canto superior direito

### Teste 2: Busca por CPF

1. Digite um CPF válido (11 dígitos)
2. Se houver draft salvo, verá o modal
3. Clique em "Carregar Rascunho"
4. Formulário deve ser preenchido com os dados salvos

### Teste 3: Isolamento por Empresa

1. Salve um draft na empresa A com CPF 111.111.111-11
2. Faça login em outra conta (empresa B)
3. Digite o mesmo CPF 111.111.111-11
4. **NÃO deve** encontrar o draft da empresa A

### Teste 4: Indicadores Visuais

| Situação | Badge Esperado |
|----------|----------------|
| Salvando | 🟡 "Salvando..." |
| Salvo recentemente | 🟢 "Salvo há 5s" |
| Com mudanças | 🟠 "Mudanças não salvas" |
| Erro | 🔴 "Erro ao salvar" |
| Nunca salvo | 🔵 "Não salvo" |

---

## ❓ FAQ

### 1. O auto-save interfere na performance?

**Não.** O salvamento é assíncrono e só acontece se houver mudanças. O MongoDB é otimizado para escritas rápidas.

### 2. E se o usuário fechar a aba sem salvar?

O hook `useAutoSave` tenta salvar automaticamente quando o componente é desmontado (cleanup do useEffect).

### 3. Posso desabilitar o auto-save?

Sim! Passe `0` como intervalo:

```javascript
useAutoSave(formData, companyId, employeeId, 0); // desabilitado
```

### 4. Como salvar manualmente?

Use a função `saveDraft` retornada pelo hook:

```javascript
const { saveDraft } = useAutoSave(...);

<button onClick={() => saveDraft(false)}>
    Salvar Agora
</button>
```

### 5. Posso usar em outros formulários (S-2501, etc.)?

**Sim!** O hook é genérico. Basta:
1. Trocar a URL da API
2. Ajustar os campos de busca

Exemplo para S-2501:
```javascript
// No hook, trocar:
'/api/s2500/draft' → '/api/s2501/draft'
```

### 6. Como customizar o modal?

Edite o arquivo:
```
frontend/src/components/LoadDraftModal.css
```

Ou passe props customizadas no `LoadDraftModal.js`.

### 7. E se houver múltiplos drafts para o mesmo CPF?

O endpoint `/by-cpf/` retorna apenas o **mais recente** (ordenado por `updatedAt`).

Para listar todos:
```javascript
GET /api/s2500/drafts?cpf=12345678901&company_id=1
```

### 8. Funciona offline?

Não. Requer conexão com MongoDB. Para suporte offline, adicione fallback ao `localStorage`.

---

## 🔒 Segurança

### Validações Implementadas

✅ **Isolamento por empresa**: Sempre filtra por `company_id`  
✅ **Autenticação JWT**: Todos os endpoints requerem token  
✅ **Validação de CPF**: Deve ter exatamente 11 dígitos  
✅ **Sanitização**: CPF limpo antes de salvar (remove formatação)  

### Boas Práticas

- ⚠️ **Nunca** salve senhas ou dados sensíveis no draft
- ⚠️ **Sempre** valide `company_id` no backend
- ⚠️ **Use** HTTPS em produção

---

## 📊 Estrutura do Draft (MongoDB)

```javascript
{
  "_id": ObjectId("507f1f77bcf86cd799439011"),
  "company_id": 1,                    // isolamento
  "employee_id": 123,
  "cpfTrab": "12345678901",           // sem formatação
  "nrProcTrab": "00007551020255080128",
  "formData": {                        // dados completos do formulário
    "ideEvento": { ... },
    "ideEmpregador": { ... },
    "infoProcesso": { ... },
    "ideTrab": {
      "cpfTrab": "123.456.789-01",   // com formatação
      "nmTrab": "João Silva",
      ...
    },
    ...
  },
  "xmlContent": "<?xml...",           // XML gerado (se houver)
  "status": "draft",                  // draft | generated | signed | sent
  "createdAt": ISODate("2026-02-09T10:00:00Z"),
  "updatedAt": ISODate("2026-02-09T10:30:00Z"),
  "createdBy": "usuario123",
  "periodos": 12
}
```

---

## 🎨 Personalização

### Cores do Indicador

Edite `AutoSaveIndicator.css`:

```css
.autosave-success {
    background-color: #d4edda; /* verde */
    color: #155724;
    border: 1px solid #4caf50;
}

.autosave-pending {
    background-color: #fff3e0; /* laranja */
    color: #e65100;
    border: 1px solid #ff9800;
}
```

### Posição do Indicador

```css
.autosave-indicator {
    position: fixed;
    top: 20px;      /* ajustar */
    right: 20px;    /* ajustar */
    z-index: 1000;
}
```

---

## 📚 Próximos Passos (Roadmap)

- [ ] Histórico de versões de drafts
- [ ] Modo offline com localStorage
- [ ] Detecção de conflitos (edição simultânea)
- [ ] Export/Import de drafts (JSON)
- [ ] Salvamento ao trocar de step
- [ ] Debounce no auto-save (evitar salvamentos muito frequentes)

---

## 🤝 Contribuindo

1. Teste a funcionalidade
2. Reporte bugs em: [Issues](link)
3. Sugira melhorias

---

## 📞 Suporte

- **Documentação técnica**: `docs/DRAFT_AUTOSAVE_S2500.md`
- **Exemplo completo**: `frontend/src/examples/MainForm_AutoSave_Example.js`
- **Código dos hooks**: `frontend/src/hooks/useAutoSave.js`

---

**Desenvolvido para Sistema eSocial S-2500/S-2501**  
**Versão**: 1.0.0  
**Data**: 09/02/2026
