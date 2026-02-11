# ✅ CHECKLIST DE TESTES - Município Autocomplete

## 🎯 Objetivo
Validar funcionalidade de busca de município por nome no Step 3 do S-2500.

---

## 🔧 Preparação (5 minutos)

### Backend
```powershell
cd python-backend
python main.py
```
✅ API rodando em: http://localhost:8000

### Frontend
```powershell
cd frontend
npm run dev
```
✅ App rodando em: http://localhost:5173

---

## 🧪 ROTEIRO DE TESTES

### ✅ TESTE 1: Busca por Nome (PRINCIPAL)

**Tempo estimado**: 1 minuto

**Passo a passo**:
1. Abra: http://localhost:5173/s2500
2. Avance até Step 3 (Processo)
3. Preencha:
   - Origem: Processo Judicial (código 1)
   - UF da Vara: PA
4. No campo "Código do Município":
   - **Digite na busca**: `bel`
   - Aguarde 300ms
5. **Resultado esperado**:
   ```
   Dropdown aparece com:
   - 📍 Belém (PA)
   - 📍 Belém de São Francisco (PE)
   - ...
   ```
6. **Clique em**: "Belém (PA)"
7. **Resultado esperado**:
   ```
   ✅ Campo código preenchido: 1504208
   ✅ Aparece badge verde:
      📍 Belém
      Pará • Código IBGE: 1504208
   ```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 2: Código Direto (FALLBACK)

**Tempo estimado**: 30 segundos

**Passo a passo**:
1. No campo de código (primeiro input), digite: `1504208`
2. Aguarde 300ms

**Resultado esperado**:
```
✅ Aparece badge verde:
   📍 Belém
   Pará • Código IBGE: 1504208
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 3: Filtro por UF

**Tempo estimado**: 1 minuto

**Passo a passo**:
1. Selecione UF da Vara: **SP**
2. Digite na busca: `são`

**Resultado esperado**:
```
Dropdown mostra APENAS municípios de São Paulo:
- São Paulo (SP)
- São Bernardo do Campo (SP)
- São Caetano do Sul (SP)
- ...

NÃO deve mostrar:
- São Luís (MA) ❌
- São Gonçalo (RJ) ❌
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 4: Código Inválido

**Tempo estimado**: 30 segundos

**Passo a passo**:
1. Digite no campo código: `9999999` (código inexistente)
2. Aguarde resposta

**Resultado esperado**:
```
- Não deve quebrar a aplicação
- Pode mostrar mensagem de erro ou campo vazio
- NÃO deve mostrar badge verde
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 5: Sem Resultados

**Tempo estimado**: 20 segundos

**Passo a passo**:
1. Digite na busca: `xyz123abc999`

**Resultado esperado**:
```
Dropdown mostra:
"Nenhum município encontrado"
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 6: Debounce (PERFORMANCE)

**Tempo estimado**: 30 segundos

**Passo a passo**:
1. Abra DevTools (F12) → Aba Network
2. Digite rapidamente: `s` `ã` `o` ` ` `p` `a` `u` `l` `o`

**Resultado esperado**:
```
- NÃO deve fazer 9 requisições (uma por letra)
- Deve fazer APENAS 1 requisição após 300ms de pausa
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 7: Click Outside (UX)

**Tempo estimado**: 20 segundos

**Passo a passo**:
1. Digite na busca: `belém`
2. Dropdown abre com resultados
3. **Clique fora** do dropdown (em outro campo do formulário)

**Resultado esperado**:
```
✅ Dropdown fecha automaticamente
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 8: Mudança de UF (EDGE CASE)

**Tempo estimado**: 1 minuto

**Passo a passo**:
1. Selecione UF: **PA**
2. Busque: `belém`
3. Selecione: Belém (PA) - Código 1504208
4. **Mude a UF para**: **MG**

**Resultado esperado**:
```
⚠️ IMPORTANTE: Código deve permanecer 1504208
OU
✅ IDEAL: Mostrar alerta "Município não pertence ao UF selecionado"
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 9: Validação Obrigatória

**Tempo estimado**: 30 segundos

**Passo a passo**:
1. Deixe campo de código vazio
2. Tente avançar para próximo step (botão "Avançar")

**Resultado esperado**:
```
✅ Deve exibir erro: "Código do Município é obrigatório"
❌ NÃO deve permitir avançar
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

### ✅ TESTE 10: API IBGE Offline (FALLBACK)

**Tempo estimado**: 1 minuto

**Passo a passo**:
1. Abra DevTools (F12) → Aba Network
2. Clique em "Offline" (simular sem internet)
3. Digite na busca: `são paulo`

**Resultado esperado**:
```
- Mostra erro de conexão
- Usuário ainda pode digitar código manualmente
- Aplicação NÃO quebra
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

**Observações**:
_________________________________________________

---

## 📊 RESUMO DOS TESTES

| # | Teste | Status | Prioridade |
|---|-------|--------|-----------|
| 1 | Busca por Nome | ☐ | 🔴 CRÍTICA |
| 2 | Código Direto | ☐ | 🔴 CRÍTICA |
| 3 | Filtro por UF | ☐ | 🟡 ALTA |
| 4 | Código Inválido | ☐ | 🟡 ALTA |
| 5 | Sem Resultados | ☐ | 🟢 MÉDIA |
| 6 | Debounce | ☐ | 🟢 MÉDIA |
| 7 | Click Outside | ☐ | 🟢 MÉDIA |
| 8 | Mudança de UF | ☐ | 🟡 ALTA |
| 9 | Validação Obrigatória | ☐ | 🔴 CRÍTICA |
| 10 | API Offline | ☐ | 🟢 MÉDIA |

---

## 🐛 PROBLEMAS ENCONTRADOS

### Problema 1:
**Descrição**:
_________________________________________________

**Steps para reproduzir**:
1. 
2. 
3. 

**Comportamento esperado**:
_________________________________________________

**Comportamento atual**:
_________________________________________________

**Prioridade**: [ ] 🔴 Crítica | [ ] 🟡 Alta | [ ] 🟢 Média

---

### Problema 2:
**Descrição**:
_________________________________________________

**Steps para reproduzir**:
1. 
2. 
3. 

**Comportamento esperado**:
_________________________________________________

**Comportamento atual**:
_________________________________________________

**Prioridade**: [ ] 🔴 Crítica | [ ] 🟡 Alta | [ ] 🟢 Média

---

## ✅ CRITÉRIOS DE ACEITAÇÃO

Para considerar a feature **PRONTA PARA PRODUÇÃO**, TODOS os seguintes critérios devem ser atendidos:

- [ ] ✅ Busca por nome funciona (Teste 1)
- [ ] ✅ Código direto funciona (Teste 2)
- [ ] ✅ Filtro por UF funcional (Teste 3)
- [ ] ✅ Validação de obrigatoriedade (Teste 9)
- [ ] ✅ Sem erros no console
- [ ] ✅ Performance aceitável (<2s para busca)
- [ ] ✅ Funciona em Chrome, Firefox, Edge

---

## 🔧 TESTES TÉCNICOS (Backend)

### Teste API - Busca Municípios

```powershell
curl "http://localhost:8000/api/ibge/municipios?q=bel&uf=PA"
```

**Resultado esperado**:
```json
[
  {
    "codigo": "1504208",
    "nome": "Belém",
    "uf": "PA",
    "estado": "Pará"
  }
]
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

---

### Teste API - Município por Código

```powershell
curl "http://localhost:8000/api/ibge/municipio/1504208"
```

**Resultado esperado**:
```json
{
  "codigo": "1504208",
  "nome": "Belém",
  "uf": "PA",
  "estado": "Pará",
  "microrregiao": {...},
  "mesorregiao": {...}
}
```

**Status**: [ ] ✅ Passou | [ ] ❌ Falhou

---

## 📸 EVIDÊNCIAS (Opcional)

Cole aqui prints de tela se encontrar bugs:

1. 

2. 

3. 

---

## ✍️ ASSINATURA

**Testado por**: _________________________________

**Data**: ____/____/2026

**Tempo total de teste**: ________ minutos

**Aprovado para produção**: [ ] SIM | [ ] NÃO

**Comentários finais**:
_________________________________________________
_________________________________________________
_________________________________________________

---

**Versão do Checklist**: 1.0.0  
**Última atualização**: 09/02/2026
