# 🚀 GUIA RÁPIDO - Teste do Município Autocomplete

## ✅ O QUE FOI IMPLEMENTADO

### Backend
✅ **Endpoints IBGE criados** (sem autenticação):
- `GET /api/ibge/municipios?q={busca}&uf={estado}` - Buscar municípios
- `GET /api/ibge/municipio/{codigo}` - Buscar por código IBGE

✅ **CORREÇÃO APLICADA (09/02/2026)**: Busca agora é **insensível a acentos**!
- Digite `maraba` → encontra **Marabá** ✅
- Digite `belem` → encontra **Belém** ✅
- Digite `sao` → encontra **São Paulo** ✅

✅ **Testado e funcionando**:
```bash
# Teste 1: Busca por nome (COM acentos no resultado)
curl http://localhost:8001/api/ibge/municipios?q=maraba&uf=PA
# Retorna: [{"codigo":"1504208","nome":"Marabá",...}]

# Teste 2: Busca por nome parcial
curl http://localhost:8001/api/ibge/municipios?q=bel&uf=PA
# Retorna: Belém, Belterra, Abel Figueiredo, etc.

# Teste 3: Busca por código
curl http://localhost:8001/api/ibge/municipio/1501402
# Retorna: {"codigo":"1501402","nome":"Belém","uf":"PA",...}
```

### Frontend
✅ **Componente criado**:
- `frontend/src/components/MunicipioAutocomplete.js` (280 linhas)

✅ **Integrado em**:
- `frontend/src/components/wizard/Step3ProcessInfo.js`

---

## 🔧 COMO TESTAR (3 minutos)

### 1️⃣ Inicie o Backend (se não estiver rodando)

```powershell
cd python-backend
py main.py
```

✅ **Verificar**: Console deve mostrar `INFO: Uvicorn running on http://0.0.0.0:8001`

---

### 2️⃣ Inicie o Frontend

```powershell
cd frontend
npm start
```

📌 **Se aparecer "porta 3000 já em uso"**:
- Digite: **Y** (Yes) para usar outra porta (3001, 3002, etc.)

✅ **Verificar**: Console mostra `webpack compiled successfully` ou similar

---

### 3️⃣ Teste a Funcionalidade

#### Navegue até:
```
http://localhost:3000/s2500
```

(Ou porta que o frontend abriu: 3001, 3002, etc.)

#### Passo a passo:

1. **Avance até Step 3 (Processo)**

2. **Preencha**:
   - **Origem**: Processo Judicial (código 1)
   - **UF da Vara**: PA (Pará)

3. **No campo "Código do Município"**:
   
   **TESTE A - Busca por nome**:
   - Digite na caixa de busca: `bel`
   - Aguarde dropdown aparecer
   - ✅ Deve mostrar: Belém (PA), Belterra (PA), etc.
   - Clique em "Belém (PA)"
   - ✅ Código deve preencher: 1501402
   - ✅ Deve aparecer badge verde:
     ```
     📍 Belém
     Pará • Código IBGE: 1501402
     ```

   **TESTE B - Busca SEM acento (NOVO - Marabá)**:
   - Digite na caixa de busca: `maraba` (sem acento)
   - ✅ Deve mostrar: Marabá (PA)
   - Clique em "Marabá (PA)"
   - ✅ Código deve preencher: 1504208
   - ✅ Badge verde: "📍 Marabá - Pará • Código: 1504208"

   **TESTE C - Código direto**:
   - Digite no campo de código: `1501402`
   - ✅ Deve aparecer badge verde automaticamente

---

## 🎯 TESTES ADICIONAIS

### Filtro por UF (30 segundos)

1. Altere "UF da Vara" para: **SP**
2. Busque: `são`
3. ✅ Deve mostrar APENAS municípios de SP:
   - São Paulo (SP)
   - São Bernardo do Campo (SP)
   - ...
4. ❌ NÃO deve mostrar São Luís (MA)

### Sem resultados (10 segundos)

1. Digite: `xyz999`
2. ✅ Deve mostrar: "Nenhum município encontrado"

### Loading (5 segundos)

1. Digite: `são paulo`
2. ✅ Deve mostrar: "🔄 Buscando municípios..." (rápido)

---

## 🐛 TROUBLESHOOTING

### ❌ Backend não inicia

**Erro**: `python' is not recognized`

**Solução**:
```powershell
py main.py   # Tente com 'py' ao invés de 'python'
```

---

### ❌ Dropdown não aparece

**Debug**:
1. Abra DevTools (F12)
2. Vá em **Console**
3. Digite no campo de busca
4. Veja se aparece erro de CORS ou requisição

**Possível causa**: Frontend não está apontando para `http://localhost:8001`

**Verificar em**: `frontend/src/components/MunicipioAutocomplete.js` (linha ~30)
```javascript
const response = await axios.get(`http://localhost:8001/api/ibge/municipios`, {...})
```

---

### ❌ Frontend não compila

**Error**: `Module not found: Can't resolve '../MunicipioAutocomplete'`

**Solução**:
```powershell
# Reinicie o servidor
Ctrl+C
npm start
```

---

### ❌ CORS error

**Error console**: `blocked by CORS policy`

**Solução**: Verifique em `python-backend/main.py` se CORS está configurado:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    ...
)
```

---

## 📊 CHECKLIST DE VALIDAÇÃO

Use este checklist para confirmar que tudo funciona:

- [ ] Backend rodando (porta 8001)
- [ ] Frontend rodando (porta 3000/3001)
- [ ] Navegou até Step 3 do S-2500
- [ ] Buscou município por nome
- [ ] Dropdown apareceu com resultados
- [ ] Clicou em município e código preencheu
- [ ] Badge verde apareceu com nome do município
- [ ] Testou digitar código direto
- [ ] Filtro por UF funcionou
- [ ] Sem erros no console (F12)

---

## 📝 ARQUIVOS MODIFICADOS/CRIADOS

### Arquivos Criados (2):
```
frontend/src/components/
└── MunicipioAutocomplete.js          (280 linhas - NOVO)

docs/
├── MUNICIPIO_AUTOCOMPLETE_S2500.md   (450 linhas - NOVO)
└── CHECKLIST_TESTE_MUNICIPIO_AUTOCOMPLETE.md (NOVO)
```

### Arquivos Modificados (2):
```
python-backend/
└── main.py                            (2 endpoints adicionados)

frontend/src/components/wizard/
└── Step3ProcessInfo.js                (3 linhas modificadas)
```

---

## 🎉 RESULTADO ESPERADO

### Antes:
```
[Código do Município: ________]
     ↓ Usuário precisa pesquisar código externamente
```

### Depois:
```
[Código: 1501402] [🔍 Buscar: belém___]
                        ↓
                  [📍 Belém (PA)]
                  [📍 Belterra (PA)]
                        ↓ Clica
[Código: 1501402] [✓ Belém selecionado]

📍 Belém
Pará • Código IBGE: 1501402
```

---

## ✅ PRÓXIMOS PASSOS

Após testar:

1. Se funcionar perfeitamente:
   - ✅ Feature pronta para uso
   - Pode documentar no CHANGELOG

2. Se encontrar bugs:
   - Relate o comportamento esperado vs. atual
   - Tire print de tela do console (F12)
   - Compartilhe mensagem de erro

3. Melhorias futuras (opcional):
   - Cache local de municípios
   - Histórico de buscas recentes
   - Atalho de teclado (setas + Enter)

---

**Arquivos de referência**:
- Documentação completa: `docs/MUNICIPIO_AUTOCOMPLETE_S2500.md`
- Checklist de testes: `docs/CHECKLIST_TESTE_MUNICIPIO_AUTOCOMPLETE.md`

**Status**: ✅ Backend testado e funcionando | ⏳ Frontend aguardando teste

---

**Última atualização**: 09/02/2026  
**Tempo estimado de teste**: 3-5 minutos
