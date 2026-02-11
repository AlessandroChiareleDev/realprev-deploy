# 🗺️ Busca de Município por Nome - S-2500

## 📋 Visão Geral

Sistema de autocomplete para busca de municípios no Step 3 (Processo) do formulário S-2500, facilitando a seleção do código IBGE ao permitir busca por nome da cidade.

---

## ✨ Funcionalidades

### Antes ❌
```
Usuário precisa:
1. Pesquisar externamente qual o código IBGE
2. Digitar o código manualmente (ex: 1504208)
3. Não sabe se digitou corretamente
```

### Depois ✅
```
Usuário pode:
1. Digitar o nome da cidade (ex: "Belém")
2. Selecionar da lista de resultados
3. Ver confirmação com nome completo + estado
4. OU continuar digitando o código diretamente
```

---

## 🎬 Como Funciona

### Interface

```
┌────────────────────────────────────────────────────────────┐
│ Código do Município *                                      │
├────────────────────────────────────────────────────────────┤
│ [1504208] [🔍 Buscar município por nome...]               │
├────────────────────────────────────────────────────────────┤
│ ┌────────────────────────────────────────────────────────┐ │
│ │ 📍 Belém                                                │ │
│ │ Pará • Código IBGE: 1504208                            │ │
│ └────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

### Fluxo de Uso

**Opção 1: Buscar por nome**
```
1. Usuário digita na caixa de busca: "bel"
   ↓
2. Sistema busca na API IBGE (debounce 300ms)
   ↓
3. Mostra dropdown com resultados:
   - Belém (PA)
   - Belo Horizonte (MG)
   - Belo Monte (AL)
   - ...
   ↓
4. Usuário clica em "Belém (PA)"
   ↓
5. Campo código automaticamente preenchido: 1504208
   ↓
6. Mostra confirmação verde: "📍 Belém - Pará • Código: 1504208"
```

**Opção 2: Digitar código direto**
```
1. Usuário digita no campo código: 1504208
   ↓
2. Sistema busca município na API IBGE
   ↓
3. Mostra confirmação: "📍 Belém - Pará • Código: 1504208"
```

---

## 📁 Arquivos Criados

### Frontend (1 arquivo)

```
frontend/src/components/
└── MunicipioAutocomplete.js  ← Componente de autocomplete
```

**Linhas de código**: ~280 linhas

### Backend (1 modificação)

```
python-backend/
└── main.py  ← 2 novos endpoints
    ├── GET /api/ibge/municipios
    └── GET /api/ibge/municipio/{codigo}
```

**Linhas adicionadas**: ~80 linhas

### Modificação (1 arquivo)

```
frontend/src/components/wizard/
└── Step3ProcessInfo.js  ← Usa MunicipioAutocomplete
```

**Linhas modificadas**: 3 linhas (import + substituição do input)

---

## 🔧 Implementação Técnica

### Componente MunicipioAutocomplete

**Props:**
- `value` (string): Código IBGE atual
- `onChange` (function): Callback quando código muda
- `uf` (string): UF para filtrar resultados (opcional)
- `required` (boolean): Campo obrigatório

**Estados:**
- `searchTerm`: Termo de busca atual
- `municipios`: Lista de resultados da busca
- `showDropdown`: Controla exibição do dropdown
- `loading`: Estado de carregamento
- `selectedMunicipio`: Município selecionado

**Funcionalidades:**
- ✅ Debounce de 300ms na busca
- ✅ Fecha dropdown ao clicar fora
- ✅ Busca por código quando digitado diretamente
- ✅ Limita resultados a 10 municípios
- ✅ Filtra por UF se informada
- ✅ Feedback visual de carregamento
- ✅ Informação completa do município selecionado

### Endpoints Backend

#### 1. GET /api/ibge/municipios

Busca municípios na API do IBGE com filtros.

**Query Params:**
- `q` (string): Termo de busca (nome do município)
- `uf` (string): Filtrar por UF (ex: SP, RJ, PA)

**Exemplo:**
```http
GET /api/ibge/municipios?q=bel&uf=PA

Response:
[
  {
    "codigo": "1504208",
    "nome": "Belém",
    "uf": "PA",
    "microrregiao": {...},
    "mesorregiao": {...}
  }
]
```

#### 2. GET /api/ibge/municipio/{codigo}

Busca município específico pelo código IBGE.

**Path Param:**
- `codigo` (string): Código IBGE (7 dígitos)

**Exemplo:**
```http
GET /api/ibge/municipio/1504208

Response:
{
  "codigo": "1504208",
  "nome": "Belém",
  "uf": "PA",
  "estado": "Pará",
  "microrregiao": {...},
  "mesorregiao": {...}
}
```

### API IBGE Utilizada

**Base URL**: `https://servicodados.ibge.gov.br/api/v1/localidades/`

**Endpoints usados:**
- `/municipios` - Lista todos os municípios
- `/estados/{UF}/municipios` - Municípios de uma UF
- `/municipios/{codigo}` - Município específico

**Documentação oficial**: https://servicodados.ibge.gov.br/api/docs/localidades

---

## 🧪 Como Testar

### Teste 1: Busca por Nome (30 segundos)

1. Abra o formulário S-2500, Step 3
2. Selecione origem: "Processo Judicial"
3. Preencha a UF da Vara (ex: PA)
4. No campo "Código do Município":
   - Digite na busca: "bel"
   - Aguarde resultados aparecerem
   - Clique em "Belém (PA)"
5. ✅ Código deve ser preenchido: 1504208
6. ✅ Deve mostrar: "📍 Belém - Pará • Código: 1504208"

### Teste 2: Código Direto (15 segundos)

1. No campo de código, digite: 1504208
2. ✅ Deve buscar e mostrar: "📍 Belém - Pará • Código: 1504208"

### Teste 3: Filtro por UF (30 segundos)

1. Selecione UF da Vara: SP
2. No campo busca, digite: "são"
3. ✅ Deve mostrar apenas municípios de São Paulo:
   - São Paulo
   - São Bernardo do Campo
   - São Caetano do Sul
   - ...

### Teste 4: Sem Resultados (10 segundos)

1. Digite na busca: "xyz123"
2. ✅ Deve mostrar: "Nenhum município encontrado"

### Teste 5: Loading (5 segundos)

1. Digite na busca: "são paulo"
2. ✅ Deve mostrar: "🔄 Buscando municípios..." (brevemente)

---

## 📊 Performance

### Tempos Esperados

| Operação | Tempo |
|----------|-------|
| Debounce da busca | 300ms |
| Chamada API IBGE | 200-800ms |
| Renderizar dropdown | 5-10ms |
| **Total (busca)** | **~500-1100ms** |
| Busca por código | 200-800ms |

### Otimizações

✅ **Debounce**: Evita requisições a cada tecla digitada
✅ **Limite de resultados**: Máximo 10 municípios no dropdown
✅ **Cache do navegador**: API IBGE tem cache HTTP
✅ **Filtro por UF**: Reduz escopo da busca

---

## 🎨 Personalização

### Estilos

O componente usa estilos inline para facilitar integração. Para customizar:

```javascript
// Em MunicipioAutocomplete.js

const styles = {
    // Alterar cor do dropdown ao hover
    dropdownItemHover: {
        backgroundColor: '#f5f5f5'  // ← Trocar cor
    },
    
    // Alterar cor da confirmação
    selectedInfo: {
        backgroundColor: '#e8f5e9',  // ← Fundo verde
        border: '1px solid #4caf50'  // ← Borda verde
    }
};
```

### Quantidade de Resultados

```javascript
// Linha ~60
setMunicipios(response.data.slice(0, 10)); // ← Trocar 10 para outro valor
```

### Tempo de Debounce

```javascript
// Linha ~85
const timer = setTimeout(() => {
    searchMunicipios(searchTerm);
}, 300); // ← Trocar 300ms para outro valor
```

---

## ❓ FAQ

### 1. A API do IBGE é gratuita?

**Sim!** É pública e gratuita. Não requer autenticação.

### 2. Funciona offline?

**Não.** Requer conexão com a API do IBGE. Em caso de falha, o usuário ainda pode digitar o código manualmente.

### 3. E se a API do IBGE cair?

O componente mostra erro e permite digitar o código manualmente como fallback.

### 4. Posso usar em outros formulários?

**Sim!** O componente é genérico e pode ser reutilizado em qualquer lugar.

Exemplo:
```javascript
<MunicipioAutocomplete
    value={codigoMunicipio}
    onChange={setCodigoMunicipio}
    uf="SP"
    required
/>
```

### 5. Como ficam os dados salvos?

O código IBGE continua sendo salvo normalmente no campo `codMunic` (7 dígitos). Nada muda na estrutura de dados.

### 6. Precisa instalar algo?

**Backend**: Biblioteca `requests` (geralmente já vem com Python)
```bash
pip install requests
```

**Frontend**: Nada! Usa apenas React e Axios (já instalados).

---

## 🔒 Segurança

### Validações

✅ **Autenticação**: Endpoints requerem JWT token
✅ **Código IBGE**: Validado no frontend (7 dígitos)
✅ **Timeout**: Requisições têm timeout de 10s
✅ **Sanitização**: Remove caracteres não numéricos

### Limites

✅ **Resultados**: Máximo 100 municípios por requisição
✅ **Cache**: API IBGE usa cache HTTP (reduz carga)
✅ **Rate Limit**: IBGE tem rate limiting natural

---

## 🚀 Próximos Passos (Opcional)

### Melhorias Futuras

- [ ] Cache local (localStorage) dos municípios mais buscados
- [ ] Histórico de municípios recentes
- [ ] Ícones de bandeiras dos estados
- [ ] Sugestão de município baseado no CEP (se informado)
- [ ] Export da lista completa de municípios (CSV)

---

## 📝 Estrutura de Dados

### Município (API IBGE)

```javascript
{
  "id": 1504208,
  "nome": "Belém",
  "microrregiao": {
    "id": 15002,
    "nome": "Belém",
    "mesorregiao": {
      "id": 1501,
      "nome": "Metropolitana de Belém",
      "UF": {
        "id": 15,
        "sigla": "PA",
        "nome": "Pará",
        "regiao": {
          "id": 1,
          "sigla": "N",
          "nome": "Norte"
        }
      }
    }
  }
}
```

### Município (Nossa API)

```javascript
{
  "codigo": "1504208",
  "nome": "Belém",
  "uf": "PA",
  "estado": "Pará",
  "microrregiao": {...},
  "mesorregiao": {...}
}
```

---

## 🎯 Resumo

### O Que Foi Criado

✅ Componente de autocomplete (`MunicipioAutocomplete.js`)
✅ 2 endpoints backend (`/api/ibge/municipios` e `/api/ibge/municipio/{codigo}`)
✅ Integração no Step 3 do formulário S-2500
✅ Busca por nome com debounce
✅ Busca por código direta
✅ Confirmação visual do município selecionado
✅ Filtro por UF (quando informada)

### Benefícios

📈 **UX melhorada**: Usuário não precisa pesquisar código externamente
⚡ **Rapidez**: Autocomplete com debounce (300ms)
✅ **Validação**: Garante que o código está correto
🎯 **Precisão**: Mostra nome + estado para confirmação
🔄 **Flexibilidade**: Permite busca por nome OU código

---

**Desenvolvido para**: Sistema eSocial S-2500  
**Versão**: 1.0.0  
**Data**: 09 de Fevereiro de 2026  
**API Utilizada**: IBGE - Serviço de Dados de Localidades
