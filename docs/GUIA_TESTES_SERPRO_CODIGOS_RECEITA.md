# 🧪 Guia de Testes - Códigos de Receita via SERPRO

## 📋 Objetivo
Validar que a substituição da lógica provisória (natJur) pela API SERPRO está funcionando corretamente para determinar os códigos de receita INSS e GILRAT.

---

## ✅ Pré-requisitos

1. **Backend rodando**: `cd python-backend && python main.py`
2. **Frontend rodando**: `cd frontend && npm run dev`
3. **MongoDB ativo**: Para cache SERPRO
4. **Credenciais SERPRO configuradas**: Variáveis de ambiente no `.env`

---

## 🧪 Casos de Teste

### **Teste 1: Empresa NÃO Optante Simples Nacional**

#### Setup:
```
CNPJ: 12.345.678/0001-90 (qualquer CNPJ válido não optante)
CNAE: 6201-5/00 (Desenvolvimento de programas de computador)
```

#### Passos:
1. Preencher CNPJ na aba **Empregador**
2. Aguardar consulta automática SERPRO
3. Verificar exibição:
   - ✅ **Optante Simples Nacional: NÃO**
   - ✅ **Optante MEI: NÃO**
   - ✅ **Situação: NAO_OPTANTE**
4. Preencher dados do processo e trabalhador
5. Executar cálculo

#### Resultado Esperado:
```
Console Logs (Backend):
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: False
   Optante MEI: False
   Situação: NAO_OPTANTE
   CNAE: 6201-5/00 (limpo: 62015)
   Entidade sem fins lucrativos (CNAE 9700-5/00): NÃO
   📝 Código Receita INSS (NÃO Optante - via SERPRO): 108201
   📝 Código Receita GILRAT (NÃO Optante - via SERPRO): 164651

Tabela de Resultados:
┌──────────┬──────────────┬──────────────┬────────────────────┐
│ Período  │ INSS Valor   │ GILRAT Valor │ Código Receita     │
├──────────┼──────────────┼──────────────┼────────────────────┤
│ 01/2024  │ R$ 1.000,00  │ R$ 50,00     │ INSS: 108201       │
│          │              │              │ GILRAT: 164651     │
└──────────┴──────────────┴──────────────┴────────────────────┘
```

---

### **Teste 2: Entidade sem Fins Lucrativos (CNAE 9700-5/00)**

#### Setup:
```
CNPJ: 98.765.432/0001-10 (qualquer CNPJ válido)
CNAE: 9700-5/00 (Atividades de organizações associativas)
```

#### Passos:
1. Preencher CNPJ na aba **Empregador**
2. **Importante**: Definir CNAE como **9700-5/00**
3. Aguardar consulta SERPRO
4. Executar cálculo

#### Resultado Esperado:
```
Console Logs (Backend):
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: False
   Optante MEI: False
   Situação: NAO_OPTANTE
   CNAE: 9700-5/00 (limpo: 9700500)
   Entidade sem fins lucrativos (CNAE 9700-5/00): SIM
   📝 Código Receita INSS (Entidade sem fins lucrativos CNAE 9700-5/00): 108253  ⬅️ CÓDIGO ESPECIAL
   📝 Código Receita GILRAT (Entidade sem fins lucrativos CNAE 9700-5/00): 164651

Tabela de Resultados:
┌──────────┬──────────────┬──────────────┬────────────────────┐
│ Período  │ INSS Valor   │ GILRAT Valor │ Código Receita     │
├──────────┼──────────────┼──────────────┼────────────────────┤
│ 01/2024  │ R$ 1.000,00  │ R$ 50,00     │ INSS: 108253 ⭐    │
│          │              │              │ GILRAT: 164651     │
└──────────┴──────────────┴──────────────┴────────────────────┘
```

---

### **Teste 3: MEI (Microempreendedor Individual)**

#### Setup:
```
CNPJ: 11.222.333/0001-44 (qualquer CNPJ MEI)
```

#### Passos:
1. Preencher CNPJ na aba **Empregador**
2. Aguardar consulta SERPRO
3. Verificar exibição:
   - ✅ **Optante MEI: SIM**
   - ⚠️ **Aviso**: Cálculo especial para MEI (3%)
4. Executar cálculo

#### Resultado Esperado:
```
Console Logs (Backend):
🏢 MEI DETECTADO - Aplicando cálculo simplificado:
   Contribuição Patronal = (Base Mensal + 13º) × 3%
   Código Receita INSS: 108257
   Código Receita Patronal: 113857
   GILRAT: R$ 0,00 (MEI não tem GILRAT)

Tabela de Resultados:
┌──────────┬──────────────┬──────────────┬────────────────────┐
│ Período  │ INSS Valor   │ Contrib.Pat. │ Código Receita     │
├──────────┼──────────────┼──────────────┼────────────────────┤
│ 01/2024  │ R$ 1.000,00  │ R$ 30,00     │ INSS: 108257       │
│          │              │ (3%)         │ Patronal: 113857   │
└──────────┴──────────────┴──────────────┴────────────────────┘
```

---

### **Teste 4: Cache MongoDB - Consulta Repetida**

#### Passos:
1. Executar **Teste 1** (primeira consulta SERPRO)
2. Aguardar exibição: "ℹ️ Dados obtidos do cache..."
3. **Fechar navegador e reabrir**
4. Preencher **MESMO CNPJ** novamente

#### Resultado Esperado:
```
Frontend:
✅ Consulta Simples Nacional / MEI (SERPRO)
ℹ️ Dados obtidos do cache (última consulta há menos de 90 dias)

Backend Logs:
S-2501 Simples Nacional 12345678000190: CACHE HIT
Usando dados em cache, sem consultar API SERPRO
```

**Performance**: Consulta deve ser **instantânea** (< 100ms)

---

### **Teste 5: Optante Simples Nacional - CNAE Regular**

#### Setup:
```
CNPJ: (consultar CNPJ real optante Simples)
CNAE: 6201-5/00 (Desenvolvimento de software - NÃO está na lista especial)
```

#### Passos:
1. Preencher CNPJ optante
2. Aguardar consulta SERPRO
3. Verificar aviso no frontend:
   - 💡 **"Empresas optantes pelo Simples Nacional possuem tratamento tributário diferenciado"**
4. Preencher CNAE **6201-5/00**
5. Executar cálculo

#### Resultado Esperado:
```
Frontend:
✅ Consulta Simples Nacional / MEI (SERPRO)
   Optante Simples Nacional: SIM ✅
   Data Opção Simples: 2020-01-01

Backend Logs:
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: True
   Optante MEI: False
   Situação: OPTANTE
   CNAE: 6201-5/00 (3 primeiros dígitos: 620 - NÃO está na lista especial)
   📝 Aplicando cálculo GERAL (CNAE não está na lista Simples especial)
   📝 Código Receita INSS: 108201
   📝 Código Receita GILRAT: 164651

Tabela de Resultados:
┌──────────┬──────────────┬──────────────┬────────────────────┐
│ Período  │ INSS Valor   │ GILRAT Valor │ Código Receita     │
├──────────┼──────────────┼──────────────┼────────────────────┤
│ 01/2024  │ R$ 1.000,00  │ R$ 50,00     │ INSS: 108201       │
│          │              │              │ GILRAT: 164651     │
└──────────┴──────────────┴──────────────┴────────────────────┘
```

---

### **Teste 6: Optante Simples Nacional - CNAE ESPECIAL (Construção Civil)**

#### Setup:
```
CNPJ: (consultar CNPJ real optante Simples)
CNAE: 4120-4/00 (Construção de edifícios - ESTÁ na lista especial)
```

**Lista CNAEs Especiais para Simples Nacional:**
- **411**, **412** (Incorporação, Construção de edifícios)
- **421**, **422**, **429** (Obras de infraestrutura, Instalações)
- **431**, **432**, **433**, **439** (Demolição, Instalações elétricas, hidráulicas, etc.)
- **691**, **692** (Atividades jurídicas, contábeis)
- **811**, **812**, **813** (Serviços combinados de apoio)

#### Passos:
1. Preencher CNPJ optante Simples
2. Aguardar consulta SERPRO confirmar: **Optante Simples = SIM**
3. Preencher CNAE **4120-4/00** (Construção de edifícios)
4. Preencher dados trabalhador e processo
5. Executar cálculo

#### Resultado Esperado:
```
Backend Logs:
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: True
   Optante MEI: False
   Situação: OPTANTE
   CNAE: 4120-4/00 (3 primeiros dígitos: 412 ✅ - ESTÁ na lista especial)
   
🏗️ OPTANTE SIMPLES + CNAE ESPECIAL DETECTADO:
   Aplicando cálculo diferenciado para Simples Nacional + CNAE 412
   
📝 Cálculos aplicados:
   Contribuição Patronal = (Base + 13º) × FPAS.percentual
   Código Receita Contrib. Patronal: 113853
   
   GILRAT = (Base + 13º) × CNAE.rat
   Código Receita GILRAT: 164652
   
   FAE = (Base + 13º) × Empregador.fae_id
   Código Receita FAE: 114152
   
   INSS Total = (mantém valor calculado)
   Código Receita INSS: 108251 ⭐

Tabela de Resultados:
┌──────────┬──────────┬──────────┬──────────┬──────────┬────────────────────┐
│ Período  │ INSS     │ Contrib  │ GILRAT   │ FAE      │ Código Receita     │
│          │          │ Patronal │          │          │                    │
├──────────┼──────────┼──────────┼──────────┼──────────┼────────────────────┤
│ 01/2024  │ R$ 1.000 │ R$ 200   │ R$ 30    │ R$ 10    │ INSS: 108251 ⭐    │
│          │          │ (20%)    │ (3%)     │ (1%)     │ Patronal: 113853   │
│          │          │          │          │          │ GILRAT: 164652     │
│          │          │          │          │          │ FAE: 114152        │
└──────────┴──────────┴──────────┴──────────┴──────────┴────────────────────┘
```

**Validações Importantes:**
- [ ] CNAE começando com **412** deve acionar lógica especial
- [ ] Código INSS = **108251** (diferente do padrão 108201)
- [ ] Código Contrib Patronal = **113853**
- [ ] Código GILRAT = **164652** (diferente do padrão 164651)
- [ ] Código FAE = **114152**

---

## 🔍 Checklist de Validação

### Frontend
- [ ] Seção "Consulta Simples Nacional / MEI (SERPRO)" aparece para CNPJ
- [ ] Indicador visual verde (✅) para optante, laranja (⚠️) para não optante
- [ ] Exibe **Optante Simples Nacional: SIM/NÃO**
- [ ] Exibe **Optante MEI: SIM/NÃO**
- [ ] Exibe **Situação** retornada pela API
- [ ] Exibe ícone de cache (ℹ️) quando usar dados em cache
- [ ] Loading (🔄) aparece durante consulta
- [ ] Mensagem de erro (❌) aparece em caso de falha
- [ ] **NOVO**: Aviso diferenciado para CNAEs especiais do Simples (411, 412, 421, etc.)
- [ ] Loading (🔄) aparece durante consulta
- [ ] Mensagem de erro (❌) aparece em caso de falha

### Backend Logs
- [ ] Log: `"⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):"`
- [ ] Log: `"Optante Simples Nacional: True/False"`
- [ ] Log: `"Optante MEI: True/False"`
- [ ] Log: `"CNAE: ... (limpo: ...)"`
- [ ] Log: `"Entidade sem fins lucrativos (CNAE 9700-5/00): SIM/NÃO"`
- [ ] Log: `"📝 Código Receita INSS (...)"`
- [ ] Log: `"📝 Código Receita GILRAT (...)"`
- [ ] **NOVO**: Log: `"🏗️ OPTANTE SIMPLES + CNAE ESPECIAL DETECTADO"` (quando aplicável)
- [ ] **NOVO**: Log mostra 3 primeiros dígitos do CNAE: `"CNAE: 4120-4/00 (3 primeiros: 412)"`
- [ ] **NÃO DEVE aparecer**: `"natJur"`, `"nat_jur_especial"`, `"natJur especial"`

### Banco de Dados (MongoDB)
- [ ] Coleção `serpro_simples_cache` possui documento do CNPJ
- [ ] Documento tem campos: `cnpj`, `data`, `cached_at`, `expires_at`
- [ ] `expires_at` = `cached_at` + 90 dias
- [ ] Campo `data.optante_simples` = true/false
- [ ] Campo `data.optante_mei` = true/false

### Cálculo Final
- [ ] Tabela de resultados exibe colunas: Período, Base Cálculo, INSS, GILRAT
- [ ] Código Receita INSS correto conforme tabela
- [ ] Código Receita GILRAT = `164651` para empresas normais
- [ ] CNAE 9700-5/00 → INSS = `108253`
- [ ] MEI → INSS = `108257`, Patronal = `113857`, GILRAT = `0.00`
- [ ] **NOVO**: Optante Simples + CNAE Especial (411-813) → INSS = `108251`, Patronal = `113853`, GILRAT = `164652`, FAE = `114152`
- [ ] **NOVO**: Optante Simples + CNAE Regular → INSS = `108201`, GILRAT = `164651` (mesmo que não optante)

---

## 🐛 Troubleshooting

### **Erro: "SERPRO credentials not configured"**
```bash
# Verificar .env no python-backend
SERPRO_CNPJ_CONSUMER_KEY=seu_consumer_key
SERPRO_CNPJ_SECRET=seu_consumer_secret
```

### **Erro: "CNPJ não encontrado"**
- Verificar se CNPJ é válido (14 dígitos)
- Pode ser empresa inativa/baixada
- Tentar outro CNPJ para teste

### **Cache não funcionando**
```bash
# Verificar MongoDB rodando
mongosh
use esocial
db.serpro_simples_cache.find().pretty()
```

### **Código Receita errado**
1. Verificar logs do backend: procurar por `"📝 Código Receita"`
2. Validar se `optante_simples` e `optante_mei` estão corretos
3. Verificar se CNAE foi processado corretamente
4. **NOVO**: Se empresa é Optante Simples, verificar se CNAE está na lista especial (411-813)
5. **NOVO**: Conferir logs: `"CNAE: XXXX-X/XX (3 primeiros: XXX)"`

### **CNAE Especial não detectado**
```python
# Verificar no código se está extraindo os 3 primeiros dígitos
cnae_3_digitos = cnae_limpo[:3]  # "4120400" → "412"
if cnae_3_digitos in ["411", "412", "421", "422", "429", "431", "432", "433", "439", "691", "692", "811", "812", "813"]:
    # Aplicar códigos especiais
```

---

## 📊 Tabela de Referência - Códigos Esperados

| Situação | CNAE | Simples | MEI | INSS | Contrib Patronal | GILRAT | FAE |
|----------|------|---------|-----|------|------------------|--------|-----|
| **Empresa Normal** | 6201-5 | NÃO | NÃO | **108201** | - | **164651** | - |
| **Entidade sem Fins Lucrativos** | 9700-5/00 | NÃO | NÃO | **108253** | - | **164651** | - |
| **MEI** | Qualquer | - | SIM | **108257** | **113857** (3%) | **- (0.00)** | - |
| **Optante Simples - CNAE Regular** | 6201-5 | SIM | NÃO | **108201** | - | **164651** | - |
| **Optante Simples - CNAE Especial** | 412x-x | SIM | NÃO | **108251** ⭐ | **113853** | **164652** ⭐ | **114152** |

### **CNAEs Especiais para Optantes Simples Nacional**

Quando empresa é **Optante Simples = SIM** + CNAE inicia com:
- **411, 412** - Incorporação, Construção de edifícios
- **421, 422, 429** - Obras de infraestrutura, Instalações
- **431, 432, 433, 439** - Demolição, Instalações elétricas, hidráulicas
- **691, 692** - Atividades jurídicas, contábeis
- **811, 812, 813** - Serviços combinados de apoio

**Aplicar códigos diferenciados:**
- INSS: `108251` (ao invés de `108201`)
- Contrib Patronal: `113853` 
- GILRAT: `164652` (ao invés de `164651`)
- FAE: `114152`

---

## ✅ Critérios de Sucesso

1. ✅ **Todos os 6 testes passam sem erros** (incluindo Optante Simples com CNAE especial)
2. ✅ **Logs não mencionam `natJur` ou `nat_jur_especial`**
3. ✅ **Códigos de receita corretos em todos os cenários**
4. ✅ **Cache MongoDB funciona (consulta rápida na 2ª vez)**
5. ✅ **Frontend exibe informações SERPRO corretamente**
6. ✅ **NOVO**: CNAEs especiais (411, 412, 421, etc.) aplicam códigos diferenciados quando Optante Simples = SIM
7. ✅ **NOVO**: Logs mostram detecção de CNAE especial: `"🏗️ OPTANTE SIMPLES + CNAE ESPECIAL"`

---

**Data do Teste:** ___/___/______  
**Testador:** _________________  
**Status:** 🔴 Pendente | 🟡 Em Teste | 🟢 Aprovado
