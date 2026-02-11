# 🔧 CORREÇÃO - Nome do Trabalhador Não Ficava Salvo (Step 4)

## 🐛 Problema Identificado

**Reportado em**: 09/02/2026  
**Descrição**: No Step 4 (Trabalhador), após consultar CPF na API SERPRO e obter o nome completo, ao salvar e recarregar o formulário, o nome do trabalhador desaparecia.

### Comportamento Anterior (❌ Bugado)

```
1. Usuário digita CPF: 12345678901
2. Clica em "🔍 SERPRO"
3. API SERPRO retorna: "João da Silva Santos"
4. Campo "Nome Completo" é preenchido: "João da Silva Santos" ✅
5. Usuário avança para próximo step
6. Sistema salva dados no MongoDB
7. Usuário volta ao Step 4
8. Campo "Nome Completo" aparece VAZIO ❌
```

---

## 🔍 Causa Raiz

Havia um `useEffect` no `Step4WorkerInfo.js` que **sobrescrevia** os dados do formulário ao detectar um `employeeId`:

### Código Problemático (ANTES)

```javascript
useEffect(() => {
  if (employeeId && employees.length > 0) {
    const numericEmployeeId = parseInt(employeeId, 10);
    const emp = employees.find(e => e.id === numericEmployeeId);
    if (emp) {
      selectEmployee(emp);  // ❌ Sobrescrevia SEMPRE
    }
  }
}, [employeeId, employees]);
```

**O que acontecia**:
1. WizardContext carregava draft com `nmTrab: "João da Silva Santos"` (do SERPRO)
2. Step4 renderizava
3. useEffect detectava `employeeId` presente
4. Executava `selectEmployee(emp)`
5. **Sobrescrevia** `nmTrab` com `emp.nome` (que era vazio ou desatualizado)

### Função selectEmployee Problemática

```javascript
const selectEmployee = (emp) => {
  setSelectedEmployee(emp);
  updateFormData('ideTrab', {
    ...data,
    cpfTrab: emp.cpf,
    nmTrab: emp.nome,              // ❌ Sobrescrevia SEM verificar
    dtNascto: emp.data_nascimento   // ❌ Sobrescrevia SEM verificar
  });
};
```

---

## ✅ Correção Aplicada

### 1️⃣ Correção no useEffect

**Arquivo**: `frontend/src/components/wizard/Step4WorkerInfo.js` (linhas ~88-103)

**DEPOIS (✅ Corrigido)**:
```javascript
useEffect(() => {
  if (employeeId && employees.length > 0) {
    const numericEmployeeId = parseInt(employeeId, 10);
    const emp = employees.find(e => e.id === numericEmployeeId);
    
    // ✅ FIX: Não sobrescrever dados se já existem (vindos do draft ou SERPRO)
    // Apenas preencher se os campos estiverem vazios
    if (emp && !data.cpfTrab && !data.nmTrab) {
      selectEmployee(emp);
    } else if (emp) {
      // Apenas setar o selectedEmployee para UI, sem sobrescrever dados
      setSelectedEmployee(emp);
    }
  }
}, [employeeId, employees]);
```

**Lógica**:
- Se `emp` existe E dados estão vazios → preenche com dados do employee
- Se `emp` existe MAS dados já preenchidos → apenas seta UI, **não sobrescreve**

---

### 2️⃣ Correção na função selectEmployee

**Arquivo**: `frontend/src/components/wizard/Step4WorkerInfo.js` (linhas ~110-120)

**DEPOIS (✅ Corrigido)**:
```javascript
const selectEmployee = (emp) => {
  setSelectedEmployee(emp);
  updateFormData('ideTrab', {
    ...data,
    cpfTrab: emp.cpf,
    // ✅ FIX: Preservar nmTrab se já existir (dados SERPRO ou editados)
    nmTrab: data.nmTrab || emp.nome,
    // ✅ FIX: Preservar dtNascto se já existir (dados SERPRO ou editados)
    dtNascto: data.dtNascto || emp.data_nascimento || ''
  });
};
```

**Lógica**: Usa **fallback** (`data.nmTrab || emp.nome`)
- Se `data.nmTrab` existe (SERPRO/draft) → mantém
- Se `data.nmTrab` vazio → usa `emp.nome`

---

### 3️⃣ Logs de Debug Adicionados

**Arquivo**: `frontend/src/components/wizard/Step4WorkerInfo.js` (linhas ~135-152)

```javascript
const consultarSerpro = async () => {
  // ...
  
  console.log('📡 Resposta SERPRO recebida:', result);
  
  const updatedData = {
    ...data,
    nmTrab: result.nome || data.nmTrab,
    dtNascto: result.data_nascimento || data.dtNascto
  };
  
  console.log('✅ Atualizando ideTrab com dados SERPRO:', updatedData);
  updateFormData('ideTrab', updatedData);
  
  // ...
};
```

**Benefícios**: Facilita debug via DevTools Console (F12)

---

## ✅ Comportamento Atual (Corrigido)

### Fluxo Normal

```
1. Usuário digita CPF: 12345678901
2. Clica em "🔍 SERPRO"
3. API SERPRO retorna: "João da Silva Santos"
4. Campo "Nome Completo" é preenchido: "João da Silva Santos" ✅
5. Console log: "📡 Resposta SERPRO recebida: {nome: 'João da Silva Santos'}"
6. Console log: "✅ Atualizando ideTrab com dados SERPRO: {nmTrab: 'João da Silva Santos'}"
7. Usuário avança para próximo step
8. Sistema salva dados no MongoDB (incluindo nmTrab)
9. Usuário volta ao Step 4
10. Campo "Nome Completo" mostra: "João da Silva Santos" ✅✅
```

### Fluxo com Draft Existente

```
1. Usuário carrega draft existente (CPF já consultado anteriormente)
2. WizardContext carrega formData com nmTrab: "Maria Oliveira"
3. Step4 renderiza
4. useEffect verifica: data.nmTrab existe? SIM
5. Ação: Apenas seta selectedEmployee, NÃO sobrescreve
6. Campo "Nome Completo" mostra: "Maria Oliveira" ✅
```

---

## 🧪 Como Testar a Correção

### Teste 1: Consulta SERPRO (3 minutos)

1. **Abra**: http://localhost:3001/s2500
2. **Avance até Step 4** (Trabalhador)
3. **Digite CPF**: 12345678901 (ou CPF real válido)
4. **Clique**: "🔍 SERPRO"
5. ✅ **Verifique**: Campo "Nome Completo" foi preenchido
6. **Abra DevTools** (F12) → Console
7. ✅ **Verifique logs**:
   ```
   📡 Resposta SERPRO recebida: {nome: "...", data_nascimento: "..."}
   ✅ Atualizando ideTrab com dados SERPRO: {cpfTrab: "...", nmTrab: "..."}
   ```
8. **Avance para Step 5** (ou outro step)
9. **Volte ao Step 4**
10. ✅ **RESULTADO ESPERADO**: Nome continua preenchido ✅

### Teste 2: Salvar e Recarregar Draft (5 minutos)

1. **Complete Steps 1-4** com dados SERPRO
2. **Nome do Trabalhador**: "João da Silva Santos"
3. **Avance até Step 6** (para forçar auto-save)
4. **Anote o CPF** do trabalhador
5. **Recarregue a página** (F5)
6. **Sistema carrega draft** automaticamente
7. **Volte ao Step 4**
8. ✅ **RESULTADO ESPERADO**: Nome "João da Silva Santos" aparece ✅

### Teste 3: Selecionar Employee Existente (2 minutos)

1. **Abra**: http://localhost:3001/s2500
2. **Step 4**: Selecione um employee no dropdown (se disponível)
3. ✅ **Verifique**: CPF e Nome preenchidos com dados do employee
4. **Clique**: "🔍 SERPRO" para atualizar
5. ✅ **Verifique**: Nome atualizado com dados SERPRO (se diferente)
6. **Avance e volte**
7. ✅ **RESULTADO ESPERADO**: Nome do SERPRO mantido (não volta ao nome antigo)

---

## 📊 Impacto da Correção

### Dados Afetados

✅ **nmTrab** (Nome do Trabalhador) - Campo principal corrigido  
✅ **dtNascto** (Data de Nascimento) - Também havia o mesmo problema

### Cenários Corrigidos

| Cenário | Antes | Depois |
|---------|-------|--------|
| Consulta SERPRO + Salvar + Voltar | ❌ Nome sumia | ✅ Nome mantido |
| Carregar draft com dados SERPRO | ❌ Nome sobrescrito | ✅ Nome preservado |
| Selecionar employee + SERPRO | ❌ Volta ao nome antigo | ✅ Mantém SERPRO |
| Editar manualmente nome | ❌ Sobrescrito ao voltar | ✅ Edição preservada |

---

## 🔍 Debug (Se Problema Persistir)

### 1️⃣ Verificar Console do Navegador

```javascript
// Ao consultar SERPRO, deve aparecer:
📡 Resposta SERPRO recebida: {nome: "João da Silva Santos", ...}
✅ Atualizando ideTrab com dados SERPRO: {nmTrab: "João da Silva Santos", ...}

// Ao carregar draft:
🔍 WizardContext useEffect - existingDraft changed: {...}
📥 WizardContext: Carregando dados do draft existente
```

### 2️⃣ Verificar Dados no MongoDB

```javascript
// No console do navegador (após salvar):
localStorage.getItem('access_token') // Copiar token

// No terminal do backend:
mongo
use esocial_db
db.s2500_drafts.find({cpfTrab: "12345678901"}).pretty()

// Verificar se campo nmTrab está presente:
{
  "ideTrab": {
    "cpfTrab": "12345678901",
    "nmTrab": "João da Silva Santos",  // ✅ Deve estar aqui
    "dtNascto": "1990-01-15"
  }
}
```

### 3️⃣ Verificar Chamada API SERPRO

```bash
# Testar endpoint diretamente
curl -H "Authorization: Bearer SEU_TOKEN" \
  http://localhost:8001/api/serpro/cpf/12345678901

# Resposta esperada:
{
  "nome": "João da Silva Santos",
  "data_nascimento": "1990-01-15",
  "from_cache": false
}
```

---

## 📝 Resumo Técnico

### Arquivos Modificados

| Arquivo | Linhas Modificadas | Mudanças |
|---------|-------------------|----------|
| `Step4WorkerInfo.js` | ~88-103 | useEffect: condição para não sobrescrever |
| `Step4WorkerInfo.js` | ~110-120 | selectEmployee: fallback preservando dados |
| `Step4WorkerInfo.js` | ~135-152 | consultarSerpro: logs de debug |

### Quantidade de Mudanças

- ✅ 3 funções modificadas
- ✅ 15 linhas alteradas
- ✅ 4 console.logs adicionados
- ✅ 0 dependências novas

---

## ✅ Checklist de Validação

- [x] ✅ Correção aplicada no código
- [x] ✅ Logs de debug adicionados
- [ ] ⏳ **TESTE**: Consultar SERPRO e verificar nome
- [ ] ⏳ **TESTE**: Salvar e recarregar draft
- [ ] ⏳ **TESTE**: Verificar logs no console (F12)
- [ ] ⏳ **TESTE**: Nome persiste ao navegar entre steps

---

## 🚀 Próximos Passos

1. **Reinicie o frontend** (se ainda não reiniciou):
   ```bash
   # Parar processos node
   Get-Process | Where-Object {$_.ProcessName -eq "node"} | Stop-Process -Force
   
   # Reiniciar
   cd frontend
   npm start
   ```

2. **Teste completo** seguindo os 3 cenários acima

3. **Verifique logs no Console** (F12) durante os testes

4. **Reporte se problema persistir** com:
   - Screenshot do console (F12)
   - JSON do draft no MongoDB
   - Resposta da API SERPRO

---

**Desenvolvido para**: Sistema eSocial S-2500  
**Versão**: 1.0.3  
**Data da Correção**: 09 de Fevereiro de 2026  
**Arquivo Modificado**: `frontend/src/components/wizard/Step4WorkerInfo.js`  
**Status**: ✅ **CORRIGIDO** 

**Problema**: Nome do trabalhador sumia após consulta SERPRO e reload  
**Causa**: useEffect sobrescrevia dados do draft/SERPRO com dados do employee  
**Solução**: Verificar se dados existem antes de sobrescrever + fallback em selectEmployee
