# Bug Crítico: XML Corrompido no S-2500 - RESOLVIDO ✅

## 🐛 Problema Identificado

### Sintoma
Ao assinar XML S-2500 pela segunda vez (após correção), erro:
```
Erro ao assinar XML: Extra content at the end of the document, line 65, column 11
```

### Causa Raiz
**Bug no `WizardContext.js` - linha 152:**

```javascript
const updateFormData = useCallback((section, data) => {
  setFormData(prev => ({
    ...prev,
    [section]: {
      ...prev[section],  // ❌ PROBLEMA AQUI!
      ...data
    }
  }));
}, []);
```

**O que acontece quando `prev[section]` é uma STRING:**

```javascript
const xmlGerado = "<?xml version='1.0'?>...";
const result = { ...xmlGerado };

// Resultado:
{
  0: '<',
  1: '?',
  2: 'x',
  3: 'm',
  4: 'l',
  // ... 5000+ propriedades
}
```

### Fluxo do Bug

1. **Step 8**: Usuário gera XML pela primeira vez
   - `updateFormData('xmlGerado', xmlString)` → ✅ String salva corretamente

2. **Correção**: Usuário volta e gera NOVO XML
   - `updateFormData('xmlGerado', newXmlString)` → ❌ BUG!
   - `prev['xmlGerado']` = string antiga
   - `{ ...prev['xmlGerado'], ...newXmlString }` = objeto corrompido

3. **MongoDB**: Salva objeto com 5000+ propriedades numéricas
   ```json
   {
     "xmlGerado": {
       "0": "<",
       "1": "?",
       "2": "x",
       // ...
     }
   }
   ```

4. **Assinatura**: Backend tenta reconstruir mas pode falhar se XML foi concatenado

---

## ✅ Solução Implementada

### 1. Frontend - WizardContext.js (Linha 149)

**ANTES:**
```javascript
const updateFormData = useCallback((section, data) => {
  setFormData(prev => ({
    ...prev,
    [section]: {
      ...prev[section],  // ❌ Spread em string
      ...data
    }
  }));
}, []);
```

**DEPOIS:**
```javascript
const updateFormData = useCallback((section, data) => {
  setFormData(prev => {
    const prevSection = prev[section];
    const isObject = prevSection && typeof prevSection === 'object' && !Array.isArray(prevSection);
    
    return {
      ...prev,
      [section]: isObject 
        ? { ...prevSection, ...data }  // ✅ Merge objetos
        : data                          // ✅ Substitui primitivos
    };
  });
}, []);
```

### 2. Backend - main.py (Linha 3040+)

**Reconstrução de XML corrompido:**
```python
if isinstance(xml_gerado, dict):
    try:
        # Verificar se é dict com índices numéricos
        if all(k.isdigit() for k in xml_gerado.keys()):
            max_index = max(int(k) for k in xml_gerado.keys())
            chars = [''] * (max_index + 1)
            for k, v in xml_gerado.items():
                chars[int(k)] = v
            xml_gerado = ''.join(chars)
            logging.warning(f"⚠️ XML reconstruído de dict")
```

**Detecção de XML duplicado/concatenado:**
```python
xml_declaration_count = xml_clean.count('<?xml')
esocial_close_count = xml_clean.count('</eSocial>')

if xml_declaration_count > 1:
    raise HTTPException(detail="XML duplicado detectado")

if esocial_close_count > 1:
    raise HTTPException(detail="XML concatenado detectado")
```

### 3. Script de Correção - fix_corrupted_xml.py

Para corrigir XMLs já corrompidos no MongoDB:

```bash
cd python-backend
py fix_corrupted_xml.py
```

**O que faz:**
- ✅ Varre todos os drafts S-2500
- ✅ Detecta `xmlGerado` como dict
- ✅ Reconstrói string original
- ✅ Atualiza MongoDB com string corrigida

---

## 🧪 Como Testar a Correção

### Cenário de Teste

1. **Criar S-2500 novo**
   - Step 1-7: Preencher dados
   - Step 8: Gerar XML → ✅ Deve salvar como string

2. **Modificar XML**
   - Voltar ao Step 5, alterar um campo
   - Step 8: Gerar XML novamente
   - **Verificar**: `formData.xmlGerado` ainda é string (não objeto)

3. **Assinar**
   - Ir ao Repositório
   - Assinar XML → ✅ Deve funcionar sem erro de "Extra content"

4. **Rejeição e Re-assinatura**
   - Simular rejeição eSocial
   - Corrigir campo
   - Gerar novo XML
   - Assinar novamente → ✅ Deve funcionar

---

## 📊 Impacto do Bug

### Afetado
- ✅ **S-2500** - Wizard de 8 steps
- ⚠️ **Outros wizards** que usam `updateFormData` para campos string

### Não Afetado
- ✅ **S-2501** - Não usa wizard context
- ✅ **Formulários simples** - Não fazem re-geração de dados

---

## 🔍 Diagnóstico de XML Corrompido

### Como Identificar no MongoDB

```javascript
// MongoDB Shell
db.s2500_drafts.find({
  "formData.xmlGerado": { $type: "object" }
}).count()
```

### Como Identificar no Log do Backend

```
⚠️ XML reconstruído de dict com 5847 caracteres
```

### Mensagem de Erro para Usuário

```
❌ XML duplicado detectado (2 declarações). 
   Limpe o rascunho e gere novamente.
```

---

## 🛡️ Prevenção Futura

### Code Review Checklist
- [ ] Nunca usar spread `...` em valores que podem ser strings
- [ ] Sempre verificar tipo antes de fazer merge
- [ ] Testar re-geração de dados em wizards
- [ ] Validar XML no backend ANTES de salvar arquivo

### Testes Automatizados
1. **Teste de Re-geração**: Gerar XML 2x e verificar que não duplica
2. **Teste de Tipo**: Verificar que `xmlGerado` é sempre string
3. **Teste de Assinatura**: Assinar XML gerado 2x deve funcionar

---

## 📝 Changelog

### v1.1.0 - 2026-01-26

**✅ Correções:**
- Frontend: `WizardContext.updateFormData` detecta tipo antes de merge
- Backend: Reconstrução robusta de XML corrompido
- Backend: Detecção de XML duplicado/concatenado
- Novo: Script `fix_corrupted_xml.py` para correção em massa

**⚠️ Breaking Changes:**
- Nenhum - correção é backward compatible

**📌 Migração:**
1. Atualizar código frontend/backend
2. Rodar `fix_corrupted_xml.py` para corrigir drafts existentes
3. Reiniciar aplicação

---

## 🎯 Status

- ✅ Bug identificado
- ✅ Causa raiz documentada
- ✅ Correção implementada (frontend + backend)
- ✅ Script de correção criado
- ✅ Validações extras adicionadas
- ⏳ Aguardando testes em produção

**Responsável:** GitHub Copilot  
**Data:** 26/01/2026  
**Revisado por:** Marco (usuário)
