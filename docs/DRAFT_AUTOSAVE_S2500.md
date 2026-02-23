# 💾 Sistema de Auto-Save e Carregamento de Drafts - S-2500

## 📋 Visão Geral

Sistema para salvar automaticamente os dados do formulário S-2500 e carregar drafts existentes ao selecionar um CPF.

## 🎯 Funcionalidades

### 1. **Auto-Save Periódico**
- ⏱️ **Intervalo**: A cada 30 segundos
- 💾 **Salvamento**: Automático em background
- 🔔 **Notificação**: Visual (toast) quando salvar com sucesso
- 🚫 **Condições**: Só salva se houver dados preenchidos

### 2. **Carregamento de Draft por CPF**
- 🔍 **Detecção**: Quando CPF é preenchido no Step 4 (WorkerInfo)
- ❓ **Confirmação**: Modal pergunta se deseja carregar draft existente
- 📝 **Prioridade**: Busca por `company_id` + `cpf`
- ⚠️ **Validação**: Só busca CPF válido (11 dígitos)

### 3. **Indicadores Visuais**
- 💚 **Draft Salvo**: Badge verde "Rascunho salvo"
- 🟡 **Salvando**: Badge amarelo "Salvando..."
- 🔴 **Erro**: Badge vermelho "Erro ao salvar"

## 🔧 Implementação

### Backend (main.py)

#### Endpoint Existente
```python
GET /api/s2500/drafts?company_id={id}&cpf={cpf}
```
- **Resposta**: Lista de drafts filtrados
- **Campos**: Todos os dados do formulário + metadados

#### Novo Endpoint (Opcional - Otimização)
```python
GET /api/s2500/draft/by-cpf/{cpf}?company_id={id}
```
- **Resposta**: Draft mais recente para o CPF
- **Performance**: Mais rápido que listar todos

### Frontend (MainForm.js)

#### 1. Hook de Auto-Save
```javascript
useEffect(() => {
    const autoSaveInterval = setInterval(() => {
        if (hasUnsavedChanges) {
            handleAutoSave();
        }
    }, 30000); // 30 segundos
    
    return () => clearInterval(autoSaveInterval);
}, [formData, hasUnsavedChanges]);
```

#### 2. Função de Auto-Save
```javascript
const handleAutoSave = async () => {
    if (!isDirty()) return; // Não salva se não houver mudanças
    
    setIsSaving(true);
    try {
        const response = await axios.post('/api/s2500/draft', {
            company_id: companyId,
            employee_id: employeeId,
            formData: formData,
            status: 'draft'
        });
        
        setLastSaved(new Date());
        showToast('✅ Rascunho salvo automaticamente');
    } catch (error) {
        showToast('❌ Erro ao salvar rascunho', 'error');
    } finally {
        setIsSaving(false);
    }
};
```

#### 3. Detecção de CPF Preenchido
```javascript
const handleCPFChange = async (e) => {
    const cpf = e.target.value;
    setFormData(prev => ({
        ...prev,
        ideTrab: { ...prev.ideTrab, cpfTrab: cpf }
    }));
    
    // Validar CPF (11 dígitos sem formatação)
    const cpfClean = cpf.replace(/\D/g, '');
    if (cpfClean.length === 11) {
        checkExistingDraft(cpfClean);
    }
};
```

#### 4. Verificar Draft Existente
```javascript
const checkExistingDraft = async (cpf) => {
    try {
        const response = await axios.get(
            `/api/s2500/drafts?company_id=${companyId}&cpf=${cpf}`
        );
        
        if (response.data.drafts && response.data.drafts.length > 0) {
            const latestDraft = response.data.drafts[0]; // Mais recente
            setFoundDraft(latestDraft);
            setShowLoadDraftModal(true);
        }
    } catch (error) {
        console.error('Erro ao buscar draft:', error);
    }
};
```

#### 5. Modal de Confirmação
```javascript
const LoadDraftModal = ({ draft, onConfirm, onCancel }) => {
    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>📋 Rascunho Encontrado</h2>
                <p>
                    Encontramos um rascunho salvo para este CPF:
                </p>
                <div className="draft-info">
                    <p><strong>CPF:</strong> {formatCPF(draft.cpfTrab)}</p>
                    <p><strong>Nome:</strong> {draft.formData?.ideTrab?.nmTrab || 'N/A'}</p>
                    <p><strong>Processo:</strong> {draft.nrProcTrab || 'N/A'}</p>
                    <p><strong>Última atualização:</strong> {formatDate(draft.updatedAt)}</p>
                    <p><strong>Períodos:</strong> {draft.periodos || 0}</p>
                </div>
                <p>Deseja carregar os dados deste rascunho?</p>
                <div className="modal-actions">
                    <button onClick={onConfirm} className="btn-primary">
                        ✅ Carregar Rascunho
                    </button>
                    <button onClick={onCancel} className="btn-secondary">
                        ❌ Continuar com Dados Atuais
                    </button>
                </div>
            </div>
        </div>
    );
};
```

#### 6. Carregar Draft
```javascript
const loadDraftData = (draft) => {
    setFormData(draft.formData);
    setDraftId(draft.id);
    setShowLoadDraftModal(false);
    showToast('✅ Rascunho carregado com sucesso');
};
```

## 📊 Estrutura de Dados (SQLite)

### Tabela: `s2500_drafts`

```javascript
{
    "_id": ObjectId("..."),
    "company_id": 1,
    "employee_id": 123,
    "cpfTrab": "12345678901",  // CPF sem formatação
    "nrProcTrab": "00007551020255080128",
    "formData": {
        // Todos os dados do formulário
        "ideEvento": { ... },
        "ideEmpregador": { ... },
        "infoProcesso": { ... },
        "ideTrab": {
            "cpfTrab": "123.456.789-01",  // Com formatação
            "nmTrab": "João Silva",
            ...
        },
        "infoContr": { ... },
        "infoBaseTrib": { ... },
        ...
    },
    "xmlContent": "...",  // XML gerado (se houver)
    "status": "draft",  // draft | generated | signed | sent
    "createdAt": ISODate("2026-02-09T10:00:00Z"),
    "updatedAt": ISODate("2026-02-09T10:30:00Z"),
    "createdBy": "usuario123",
    "periodos": 12
}
```

## 🔐 Segurança

### Isolamento por Empresa
- ✅ Sempre filtra por `company_id`
- ✅ Usuário só vê drafts da sua empresa
- ✅ Validação no backend via token JWT

### Validações
- ✅ CPF válido (11 dígitos)
- ✅ Dados obrigatórios preenchidos
- ✅ Sanitização de dados antes de salvar

## 🎨 UX/UI

### Indicadores
```jsx
// Badge de status
{isSaving && <span className="badge badge-warning">⏳ Salvando...</span>}
{lastSaved && !isSaving && (
    <span className="badge badge-success">
        ✅ Salvo {formatRelativeTime(lastSaved)}
    </span>
)}
```

### Toast Notifications
```javascript
const showToast = (message, type = 'success') => {
    setToast({ message, type, visible: true });
    setTimeout(() => {
        setToast({ ...toast, visible: false });
    }, 3000);
};
```

## 🧪 Casos de Teste

### 1. Auto-Save
- [ ] Salva após 30 segundos de alteração
- [ ] Não salva se formulário vazio
- [ ] Atualiza timestamp "Salvo há X minutos"
- [ ] Mostra erro se falhar

### 2. Carregamento por CPF
- [ ] Detecta CPF válido (11 dígitos)
- [ ] Busca draft no banco
- [ ] Mostra modal se encontrar
- [ ] Não mostra se não encontrar
- [ ] Filtra por empresa correta

### 3. Modal de Confirmação
- [ ] Exibe informações do draft
- [ ] Permite confirmar carregamento
- [ ] Permite cancelar e continuar
- [ ] Fecha após escolha

### 4. Isolamento
- [ ] Usuário A não vê drafts da empresa B
- [ ] CPF igual em empresas diferentes = drafts separados

## 📝 Exemplo de Uso

### Fluxo Completo

1. **Usuário acessa wizard S-2500**
   - Sistema carrega formulário vazio

2. **Usuário preenche dados do Step 1-3**
   - Auto-save inicia em background (30s)

3. **Usuário digita CPF no Step 4**
   - Sistema valida CPF
   - Busca draft existente
   - Mostra modal se encontrar

4. **Usuário escolhe carregar draft**
   - Formulário é preenchido com dados salvos
   - Continua de onde parou

5. **Sistema salva automaticamente**
   - A cada 30 segundos
   - Badge "✅ Salvo há 1 minuto"

## 🔄 Próximos Passos

### Melhorias Futuras
- [ ] Salvar ao trocar de step
- [ ] Salvar ao fechar aba (beforeunload)
- [ ] Histórico de versões
- [ ] Modo offline (LocalStorage)
- [ ] Conflito de edição simultânea
- [ ] Export/Import de drafts

## 📚 Referências

- **Código**: `MainForm.js`, `main.py`
- **Tabela**: `s2500_drafts` (SQLite / SQLAlchemy)
- **Endpoints**:
  - `GET /api/s2500/drafts`
  - `POST /api/s2500/draft`
  - `GET /api/s2500/draft/{id}`
  - `DELETE /api/s2500/draft/{id}`

---

**Status**: ✅ Implementado  
**Data**: 09/02/2026  
**Versão**: 1.0.0
