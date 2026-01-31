# Correção: Validação de Status S-2500 para Geração S-2501

**Data:** 31/01/2026  
**Componente:** `frontend/src/components/ReposWebService.js`  
**Função Afetada:** `handleXmlSubmit()`  
**Tipo:** Bug Fix - Validação de Status

---

## 📋 Problema Identificado

### Sintoma
O sistema permitia a geração do evento S-2501 mesmo quando o S-2500 possuía `STATUS = 'sent'` (Enviado ao eSocial), quando deveria bloquear e redirecionar para correção no Wizard S-2500.

### Causa Raiz
**Incompatibilidade de formato entre Frontend e Backend:**

| Camada | Formato Esperado | Formato Real |
|--------|-----------------|--------------|
| **Frontend** | Códigos curtos: `'S'`, `'RJ'`, `'E'` | ❌ Incorreto |
| **Backend** | Palavras em inglês: `'sent'`, `'rejected'`, `'error'` | ✅ Correto |

O frontend estava comparando:
```javascript
// ❌ INCORRETO
const statusBloqueados = ['S', 'RJ', 'E'];
const status = (latestS2500.status || '').toUpperCase(); // Resultado: 'SENT'
const isBlocked = statusBloqueados.includes(status); // false (!)
```

Como `'SENT'` não estava na lista `['S', 'RJ', 'E']`, a validação sempre falhava.

---

## 🔍 Investigação

### Logs do Console (Antes da Correção)
```javascript
STATUS: sent
Status normalizado (uppercase): SENT
Status bloqueados: (3) ['S', 'RJ', 'E']
❓ Status bloqueado? false ❌
  - Status === "S"? false
  - Status === "RJ"? false
  - Status === "E"? false
✅✅✅ STATUS PERMITIDO! PROSSEGUINDO... ❌ (COMPORTAMENTO INCORRETO)
```

### Mapeamento de Status do Backend
Análise do código `python-backend/main.py` revelou:

```python
# Linha 3705 - Após envio ao eSocial
"status": "sent"

# Linha 3762 - Após processamento com sucesso
"status": "processed"

# Linha 3813 - Após rejeição
"status": "rejected"

# Linha 3516/3689 - Erros
"status": "error"

# Outros status
"status": "signed"    # Linha 3479
"status": "generated" # Linha 3181
"status": "draft"     # Linha 3095
```

---

## ✅ Solução Implementada

### 1. Normalização de Status
```javascript
// ❌ ANTES
const status = (latestS2500.status || '').toUpperCase();

// ✅ DEPOIS
const status = (latestS2500.status || '').toLowerCase();
```

### 2. Array de Status Bloqueados
```javascript
// ❌ ANTES
const statusBloqueados = ['S', 'RJ', 'E'];

// ✅ DEPOIS
const statusBloqueados = ['sent', 'rejected', 'error'];
```

### 3. Mensagens de Erro Atualizadas
```javascript
// ❌ ANTES
if (status === 'S') {
    mensagemErro = '⏳ S-2500 AGUARDANDO RETORNO...';
}

// ✅ DEPOIS
if (status === 'sent') {
    mensagemErro = '⏳ S-2500 AGUARDANDO RETORNO DO eSocial...';
}
```

---

## 📊 Mapeamento Completo de Status

### Status que Bloqueiam Geração S-2501

| Status Backend | Significado | Ação do Sistema |
|---------------|-------------|-----------------|
| `sent` | Enviado ao eSocial (aguardando retorno) | ❌ Bloqueia + Mensagem "Aguardando retorno" |
| `rejected` | Rejeitado pelo eSocial com ocorrências | ❌ Bloqueia + Mensagem "Corrigir erros" |
| `error` | Erro de processamento/comunicação | ❌ Bloqueia + Mensagem "Verificar erro" |

### Status que Permitem Geração S-2501

| Status Backend | Significado | Ação do Sistema |
|---------------|-------------|-----------------|
| `processed` | Processado com Sucesso pelo eSocial | ✅ Permite geração S-2501 |
| `signed` | XML assinado (ainda não enviado) | ✅ Permite geração S-2501 |
| `generated` | XML gerado (ainda não assinado) | ✅ Permite geração S-2501 |
| `draft` | Rascunho (em edição) | ✅ Permite geração S-2501 |

---

## 🧪 Validação

### Teste Realizado
- **CPF:** `046.764.098-00`
- **Processo:** `1001918-09.2017.5.02.0046`
- **Status S-2500:** `sent`
- **Resultado Esperado:** Bloqueio com redirecionamento para Wizard S-2500
- **Resultado Obtido:** ✅ **Funcionou!**

### Logs do Console (Após a Correção)
```javascript
STATUS: sent
Status normalizado (lowercase): sent
Status bloqueados: (3) ['sent', 'rejected', 'error']
❓ Status bloqueado? true ✅
  - Status === "sent"? true
  - Status === "rejected"? false
  - Status === "error"? false
❌❌❌ STATUS BLOQUEADO! REDIRECIONANDO... ✅ (COMPORTAMENTO CORRETO)
```

---

## 📝 Arquivos Modificados

### `frontend/src/components/ReposWebService.js`

**Linhas Alteradas:** 810-880

#### Alteração 1: Normalização (Linha ~814)
```javascript
- const status = (latestS2500.status || '').toUpperCase();
+ const status = (latestS2500.status || '').toLowerCase();
```

#### Alteração 2: Array de Status Bloqueados (Linha ~829)
```javascript
- const statusBloqueados = ['S', 'RJ', 'E'];
+ const statusBloqueados = ['sent', 'rejected', 'error'];
```

#### Alteração 3: Logs de Debug (Linha ~831-835)
```javascript
- console.log('  - Status === "S"?', status === 'S');
- console.log('  - Status === "RJ"?', status === 'RJ');
- console.log('  - Status === "E"?', status === 'E');
+ console.log('  - Status === "sent"?', status === 'sent');
+ console.log('  - Status === "rejected"?', status === 'rejected');
+ console.log('  - Status === "error"?', status === 'error');
```

#### Alteração 4: Mensagens de Erro (Linha ~857-880)
```javascript
- if (status === 'S') {
+ if (status === 'sent') {
    // Mensagem para status "enviado"
}
- else if (status === 'RJ') {
+ else if (status === 'rejected') {
    // Mensagem para status "rejeitado"
}
- else if (status === 'E') {
+ else if (status === 'error') {
    // Mensagem para status "erro"
}
```

---

## 🎯 Impacto

### Funcionalidade Restaurada
✅ Sistema agora bloqueia corretamente a geração de S-2501 quando:
- S-2500 está aguardando retorno do eSocial (`sent`)
- S-2500 foi rejeitado (`rejected`)
- S-2500 apresentou erro (`error`)

### Fluxo de Validação Completo
```
┌─────────────────────────────────────┐
│ Usuário tenta gerar S-2501          │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ Sistema consulta S-2500 vinculado   │
│ GET /api/s2500/drafts?cpf=XXX       │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ Verifica campo: latestS2500.status  │
└────────────┬────────────────────────┘
             │
             ▼
      ┌──────┴──────┐
      │             │
      ▼             ▼
┌─────────┐   ┌─────────────┐
│ sent    │   │ processed   │
│ rejected│   │ signed      │
│ error   │   │ generated   │
└────┬────┘   └──────┬──────┘
     │               │
     ▼               ▼
┌─────────┐   ┌─────────────┐
│ ❌ BLOQUEIA│   │ ✅ PERMITE   │
│ Redireciona│   │ Gera S-2501 │
│ p/ Wizard │   └─────────────┘
└─────────┘
```

---

## 📚 Documentação Relacionada

- [DOCUMENTACAO_TECNICA_ESOCIAL.md](DOCUMENTACAO_TECNICA_ESOCIAL.md) - Documentação geral do sistema
- [REMOCAO_ABA_CERTIFICADO_S2501.md](REMOCAO_ABA_CERTIFICADO_S2501.md) - Remoção de redundâncias UI (mesma sprint)
- [CAMPOS_COMPARTILHADOS_S2500_S2501.md](CAMPOS_COMPARTILHADOS_S2500_S2501.md) - Campos compartilhados entre eventos

---

## 🔧 Manutenção Futura

### Se Adicionar Novo Status no Backend
1. Verificar se deve bloquear ou permitir geração S-2501
2. Adicionar ao array `statusBloqueados` (se bloquear)
3. Criar mensagem de erro personalizada (se bloquear)
4. Atualizar tabela de mapeamento neste documento

### Se Alterar Formato de Status
1. Atualizar normalização (`toLowerCase()` ou `toUpperCase()`)
2. Atualizar todos os arrays e comparações
3. Executar testes com todos os CPFs de teste
4. Verificar logs do console

---

## ✅ Checklist de Validação

- [x] Frontend bloqueia status `sent`
- [x] Frontend bloqueia status `rejected`
- [x] Frontend bloqueia status `error`
- [x] Frontend permite status `processed`
- [x] Frontend permite status `signed`
- [x] Frontend permite status `generated`
- [x] Frontend permite status `draft`
- [x] Mensagens de erro exibidas corretamente
- [x] Redirecionamento para Wizard S-2500 funcional
- [x] Logs de debug informativos
- [x] Código compilando sem erros

---

**Autor:** GitHub Copilot + Marco  
**Revisão:** 31/01/2026  
**Status:** ✅ Implementado e Validado
