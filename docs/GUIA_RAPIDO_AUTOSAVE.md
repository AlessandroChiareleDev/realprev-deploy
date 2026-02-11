# ⚡ Guia Rápido: Auto-Save em 5 Minutos

## 🎯 Objetivo
Adicionar auto-save e carregamento de drafts no formulário S-2500 existente.

---

## ✅ Checklist Rápido

### 1. Importar no MainForm.js (30 segundos)

```javascript
// No topo do arquivo MainForm.js
import { useAutoSave, useDraftSearch } from './hooks/useAutoSave';
import LoadDraftModal from './components/LoadDraftModal';
import AutoSaveIndicator from './components/AutoSaveIndicator';
```

### 2. Adicionar Estados (1 minuto)

```javascript
// Dentro do componente MainForm, junto com outros useState
const [showLoadDraftModal, setShowLoadDraftModal] = useState(false);
const [foundDraft, setFoundDraft] = useState(null);
const [lastSearchedCPF, setLastSearchedCPF] = useState(null);
```

### 3. Configurar Hooks (1 minuto)

```javascript
// Logo após os estados
const { isSaving, lastSaved, saveError, hasUnsavedChanges } = 
    useAutoSave(formData, companyId, employeeId, 30000); // 30s

const { searchDraftByCPF, isSearching } = 
    useDraftSearch(companyId);
```

### 4. Modificar Handler do CPF (2 minutos)

**ANTES:**
```javascript
const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
};
```

**DEPOIS:**
```javascript
const handleChange = async (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    
    // 🆕 ADICIONAR ESTA PARTE:
    if (name === 'cpfTrab') {
        const cpfClean = value.replace(/\D/g, '');
        if (cpfClean.length === 11 && cpfClean !== lastSearchedCPF) {
            setLastSearchedCPF(cpfClean);
            const result = await searchDraftByCPF(value);
            if (result.success && result.drafts?.length > 0) {
                setFoundDraft(result.drafts[0]);
                setShowLoadDraftModal(true);
            }
        }
    }
};
```

### 5. Adicionar Componentes ao JSX (30 segundos)

**ANTES:**
```javascript
return (
    <div className="main-form">
        {/* Seu formulário */}
    </div>
);
```

**DEPOIS:**
```javascript
return (
    <div className="main-form">
        {/* 🆕 ADICIONAR: */}
        <AutoSaveIndicator
            isSaving={isSaving}
            lastSaved={lastSaved}
            hasUnsavedChanges={hasUnsavedChanges}
            saveError={saveError}
        />
        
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
        
        {/* Seu formulário */}
    </div>
);
```

---

## 🧪 Teste Imediato

1. **Reinicie o frontend:**
```bash
npm start
```

2. **Abra o formulário S-2500**

3. **Preencha alguns campos e aguarde 30 segundos**
   - Deve aparecer badge "✅ Salvo há 5s" no canto superior direito

4. **Digite um CPF que já tem draft salvo**
   - Deve abrir modal perguntando se quer carregar

5. **Pronto! ✅**

---

## 🆘 Problemas Comuns

### "Cannot find module './hooks/useAutoSave'"

**Solução:** Verifique se criou a pasta `src/hooks/` e o arquivo está lá.

### "MongoDB não disponível"

**Solução:** Certifique-se de que o MongoDB está rodando:
```bash
# Windows
net start MongoDB

# Linux/Mac
sudo systemctl start mongod
```

### "searchDraftByCPF is not a function"

**Solução:** Verifique a importação:
```javascript
import { useDraftSearch } from './hooks/useAutoSave';
//       ^^^^^^^^^^^^^^^^^ 
```

### Badge não aparece

**Solução:** Adicione o CSS. Certifique-se de que `AutoSaveIndicator.css` está importado:
```javascript
import './components/AutoSaveIndicator.css';
```

### Modal não abre ao digitar CPF

**Solução:** Verifique:
1. CPF tem 11 dígitos? ✓
2. `company_id` está definido? ✓
3. Backend rodando? ✓
4. Existe draft salvo para este CPF? ✓

---

## 📊 Resultado Esperado

### Antes
```
[ Formulário sem feedback ]
```

### Depois
```
┌─────────────────────────────────────┐
│  [S-2500]           ✅ Salvo há 30s │  ← Indicador fixo
├─────────────────────────────────────┤
│                                     │
│  CPF: [___.___.___-__]             │
│  Nome: [____________]               │
│                                     │
│  [Salvar] [Continuar]              │
└─────────────────────────────────────┘

(Ao digitar CPF existente)
┌──────────────────────────────┐
│   📋 Rascunho Encontrado     │
│                              │
│  CPF: 123.456.789-01         │
│  Nome: João Silva            │
│  Processo: 0000755...        │
│  Atualizado: há 2 horas      │
│                              │
│  [❌ Cancelar] [✅ Carregar] │
└──────────────────────────────┘
```

---

## 🎓 Próximo Nível

Depois que funcionar, veja:
- **Documentação completa**: `docs/README_DRAFT_AUTOSAVE.md`
- **Exemplo avançado**: `frontend/src/examples/MainForm_AutoSave_Example.js`
- **Personalizar CSS**: `components/AutoSaveIndicator.css`

---

## ⏱️ Tempo Real vs Documentação

| Tarefa | Tempo Doc | Tempo Real |
|--------|-----------|------------|
| Importar | 30s | 10s (copiar/colar) |
| Estados | 1min | 20s |
| Hooks | 1min | 15s |
| Handler CPF | 2min | 1min |
| JSX | 30s | 20s |
| **TOTAL** | **5min** | **~2min** |

---

## 💡 Dica Pro

Se quiser testar AGORA sem modificar MainForm.js:

1. Copie o arquivo de exemplo:
```bash
cp frontend/src/examples/MainForm_AutoSave_Example.js frontend/src/TestAutoSave.js
```

2. Abra no navegador:
```
http://localhost:5173/test-autosave
```

3. Veja funcionando antes de integrar!

---

## ✅ Pronto!

Agora você tem:
- ✅ Auto-save a cada 30 segundos
- ✅ Detecção de drafts por CPF
- ✅ Modal de confirmação
- ✅ Indicador visual de status

**Tempo total: ~5 minutos** ⚡

---

**Dúvidas?** Veja: `docs/README_DRAFT_AUTOSAVE.md`
