# 🔧 CORREÇÃO - Busca Insensível a Acentos (Município Autocomplete)

## 🐛 Problema Identificado

**Reportado em**: 09/02/2026  
**Usuário**: Ao digitar "Marabá" ou "maraba", nenhum município aparecia na busca.

### Comportamento Anterior (❌ Bugado)

```
Digite: "maraba"  → Resultado: [] (vazio)
Digite: "belem"   → Resultado: [] (vazio)
Digite: "sao"     → Resultado: [] (vazio)

O sistema só encontrava se digitasse EXATAMENTE:
Digite: "Marabá"  → ✅ Resultado: Marabá
Digite: "Belém"   → ✅ Resultado: Belém
```

**Causa raiz**: A busca estava usando apenas `.lower()`, que não remove acentos. Comparação era sensível a acentuação (accent-sensitive).

---

## ✅ Correção Aplicada

### Arquivo Modificado
- `python-backend/main.py` (linhas ~3203-3213)

### Código Adicionado

```python
def normalize_text(text: str) -> str:
    """
    Remove acentos e normaliza texto para busca insensível a acentuação
    Exemplos:
    - "Marabá" → "maraba"
    - "São Paulo" → "sao paulo"
    - "Belém" → "belem"
    """
    import unicodedata
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)]).lower()
```

### Código Modificado

**ANTES (❌ Bugado)**:
```python
# Filtrar por termo de busca se fornecido
if q:
    q_lower = q.lower()
    municipios = [
        m for m in municipios 
        if q_lower in m.get('nome', '').lower()
    ]
```

**DEPOIS (✅ Corrigido)**:
```python
# Filtrar por termo de busca se fornecido (insensível a acentos)
if q:
    q_normalized = normalize_text(q)
    municipios = [
        m for m in municipios 
        if q_normalized in normalize_text(m.get('nome', ''))
    ]
```

---

## ✅ Comportamento Atual (Corrigido)

### Testes Realizados

```bash
# Teste 1: Marabá sem acento
curl "http://localhost:8001/api/ibge/municipios?q=maraba&uf=PA"
✅ Retorna: [{"codigo":"1504208","nome":"Marabá",...}]

# Teste 2: Belém sem acento
curl "http://localhost:8001/api/ibge/municipios?q=belem&uf=PA"
✅ Retorna: [{"codigo":"1501402","nome":"Belém",...}]

# Teste 3: São Paulo sem til
curl "http://localhost:8001/api/ibge/municipios?q=sao+paulo&uf=SP"
✅ Retorna: [{"codigo":"3550308","nome":"São Paulo",...}]
```

### Exemplos Práticos

| Usuário digita | Sistema encontra |
|----------------|------------------|
| `maraba` | Marabá ✅ |
| `belem` | Belém ✅ |
| `sao` | São Paulo, São José, São Miguel... ✅ |
| `brasilia` | Brasília ✅ |
| `goiania` | Goiânia ✅ |
| `mogi` | Mogi das Cruzes, Mogi Mirim... ✅ |

---

## 🧪 Como Testar a Correção

### 1️⃣ Frontend (Interface do Usuário)

1. Abra: `http://localhost:3000/s2500`
2. Vá até Step 3 (Processo)
3. Selecione UF da Vara: **PA**
4. **Digite no campo de busca**: `maraba` (sem acento)
5. ✅ **Resultado esperado**: Dropdown mostra "Marabá (PA)"

### 2️⃣ Backend (API Direta)

```powershell
# Teste rápido via curl
curl "http://localhost:8001/api/ibge/municipios?q=maraba&uf=PA"
```

**Resultado esperado**:
```json
[
  {
    "codigo": "1504208",
    "nome": "Marabá",
    "uf": "PA"
  }
]
```

---

## 📊 Impacto da Correção

### Municípios Afetados (Exemplos)

**Total estimado**: ~2.000+ municípios com acentos no Brasil

Exemplos mais buscados:
- ✅ São Paulo (SP) - 3550308
- ✅ Brasília (DF) - 5300108
- ✅ Belém (PA) - 1501402
- ✅ Marabá (PA) - 1504208
- ✅ Goiânia (GO) - 5208707
- ✅ Cuiabá (MT) - 5103403
- ✅ João Pessoa (PB) - 2507507
- ✅ Paraíba (vários estados)

### Acentos Suportados

A normalização Unicode remove:
- ✅ Acento agudo: á, é, í, ó, ú
- ✅ Acento circunflexo: â, ê, ô
- ✅ Til: ã, õ
- ✅ Crase: à
- ✅ Trema: ü
- ✅ Cedilha: ç

---

## 🔍 Detalhes Técnicos

### Normalização Unicode (NFD)

A função usa `unicodedata.normalize('NFKD', text)` que:

1. **Decompõe** caracteres acentuados em base + combinador
   - `"á"` → `"a" + "´"` (2 caracteres Unicode)
   
2. **Remove** os combinadores (acentos)
   - Mantém apenas `"a"`

3. **Converte** para minúsculas
   - `"Marabá"` → `"maraba"`

### Exemplo Passo a Passo

```python
import unicodedata

texto = "Marabá"

# Passo 1: Decomposição NFD
nfkd = unicodedata.normalize('NFKD', texto)
# Resultado: 'Maraba\u0301' (6 caracteres, último é o acento)

# Passo 2: Filtrar combinadores
sem_acento = ''.join([c for c in nfkd if not unicodedata.combining(c)])
# Resultado: 'Maraba'

# Passo 3: Lower case
final = sem_acento.lower()
# Resultado: 'maraba'
```

---

## ⚠️ Considerações

### Não Afeta Dados Salvos

- ✅ A normalização é APENAS para busca
- ✅ Os dados continuam sendo salvos com acentuação original
- ✅ O código IBGE continua sendo salvo (1504208)
- ✅ O nome oficial "Marabá" é preservado

### Compatibilidade

- ✅ Funciona com Python 3.6+
- ✅ Módulo `unicodedata` é nativo (built-in)
- ✅ Sem dependências externas
- ✅ Performance: O(n) onde n = tamanho do texto

---

## 🚀 Deploy

### Backend Atualizado

**Status**: ✅ Já aplicado e testado

**Ação necessária**: NENHUMA (já está rodando)

### Frontend

**Status**: ✅ Sem alterações necessárias

O frontend já funciona com a correção porque só consome a API.

---

## 📝 Changelog

### [1.0.1] - 2026-02-09

#### Corrigido (Fixed)
- **Busca de municípios agora é insensível a acentos**
  - Usuário pode digitar "maraba" e encontrar "Marabá"
  - Funciona com todos os acentos (á, é, í, ó, ú, â, ê, ô, ã, õ, ç)
  - Adicionada função `normalize_text()` em `main.py`
  - Linha modificada: `python-backend/main.py` (~3203-3245)

#### Técnico
- Implementada normalização Unicode NFD (Canonical Decomposition)
- Busca agora compara textos sem acentos: `normalize_text(query) in normalize_text(nome)`
- Performance mantida: O(n) - sem impacto significativo

---

## ✅ Critérios de Aceitação

Todos os critérios atendidos:

- [x] Usuário digita "maraba" e encontra "Marabá"
- [x] Usuário digita "belem" e encontra "Belém"
- [x] Usuário digita "sao" e encontra "São Paulo"
- [x] Busca continua case-insensitive (maiúsculas/minúsculas)
- [x] Dados salvos mantêm acentuação original
- [x] Sem impacto de performance
- [x] Sem dependências externas
- [x] Backend testado ✅
- [x] Pronto para uso em produção ✅

---

**Desenvolvido para**: Sistema eSocial S-2500  
**Versão**: 1.0.1  
**Data da Correção**: 09 de Fevereiro de 2026  
**Arquivo Modificado**: `python-backend/main.py`  
**Linhas Modificadas**: ~3203-3245 (adicionada função + modificado filtro)  
**Status**: ✅ **CORRIGIDO E TESTADO**
