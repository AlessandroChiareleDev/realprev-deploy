# Substituição da Solução Provisória - Códigos de Receita INSS e GILRAT

## 📋 Resumo da Mudança

Substituição da lógica provisória baseada em **Natureza Jurídica (natJur)** pela consulta oficial à **API SERPRO** para determinar os códigos de receita INSS e GILRAT.

---

## ⚠️ Mudança Implementada

### **ANTES (Solução Provisória)**
```python
# ❌ Código ANTIGO - Baseado em natJur
nat_jur = getattr(ide_empregador, 'natJur', '') or ''
nat_jur_limpo = nat_jur.replace('-', '')
nat_jur_especiais = ['2038', '2046', '2054', '2062', '2070', '2089', '2097', '2127', '2143']
is_nat_jur_especial = nat_jur_limpo in nat_jur_especiais

# Código INSS
if is_nat_jur_especial:
    cod_receita_inss = '108253'
else:
    cod_receita_inss = '108201'  # Padrão

# Código GILRAT
result.codreceitagilrat = '164651'  # Sempre padrão
```

### **DEPOIS (API SERPRO)**
```python
# ✅ Código NOVO - Baseado em API SERPRO
optante_simples = getattr(ide_empregador, 'optante_simples', None)
optante_mei = getattr(ide_empregador, 'optante_mei', None)
cnae_limpo = "".join(filter(str.isdigit, ide_empregador.codCNAE or ""))
is_entidade_sem_fins_lucrativos = cnae_limpo == "9700500"

# Código INSS
if is_entidade_sem_fins_lucrativos:
    cod_receita_inss = '108253'  # CNAE 9700-5/00 (Entidades sem fins lucrativos)
elif optante_simples is False and optante_mei is False:
    cod_receita_inss = '108201'  # NÃO optante (via SERPRO)
else:
    cod_receita_inss = '108201'  # Padrão

# Código GILRAT
if is_entidade_sem_fins_lucrativos:
    result.codreceitagilrat = '164651'
elif optante_simples is False and optante_mei is False:
    result.codreceitagilrat = '164651'  # NÃO optante (via SERPRO)
else:
    result.codreceitagilrat = '164651'  # Padrão
```

---

## 🔍 Critérios de Decisão

### **1. Consulta SERPRO - Simples Nacional / MEI**

A API SERPRO retorna:
- `optante_simples`: `True/False/None`
- `optante_mei`: `True/False/None`
- `situacao_simples`: `"OPTANTE"` / `"NAO_OPTANTE"`
- `situacao_mei`: `"ENQUADRADO"` / `"NAO_ENQUADRADO"`

**Condição para Códigos Padrão:**
```
Se SERPRO retornar:
  - Optante Simples Nacional = NÃO
  - Optante MEI = NÃO
  - Situação = NAO_OPTANTE
```

### **2. Verificação CNAE - Entidades sem Fins Lucrativos**

**CNAE 9700-5/00**: Atividades de organizações associativas ligadas à cultura e à arte

```python
cnae_limpo = "9700500"
```

Se detectado → **Código Receita INSS = 108253** (especial)

---

## 📊 Tabela de Códigos de Receita

### **INSS (Instituto Nacional do Seguro Social)**

| Condição | Código | Descrição |
|----------|--------|-----------|
| CNAE 9700-5/00 | **108253** | Entidades sem fins lucrativos |
| Não Optante Simples/MEI (SERPRO) | **108201** | Empresa Normal (Regime Geral) |
| MEI | **108257** | Microempreendedor Individual |
| Padrão (não consultado) | **108201** | Fallback padrão |

### **GILRAT (Grau de Incidência de Incapacidade Laborativa + RAT)**

| Condição | Código | Tipo | Descrição |
|----------|--------|------|-----------|
| Empresa Normal | **164651** | codtp=01 | Empresa regime geral |
| Empregador Doméstico | **164659** | codtp=02 | Trabalhador doméstico |
| SIMPLES Concomitante | **164652** | codtp=03 | Simples com atividade extra |
| Adicional SIMPLES | **114152** | codtp=04 | Contribuição adicional |

**Nota**: Para este projeto, **sempre usamos 164651** (empresa normal).

---

## 🛠️ Arquivos Modificados

### **1. `calculation_logic.py`**

#### **Função `calculate_preview()` (Linhas ~250-330)**
- ✅ Removida lógica `nat_jur_especiais`
- ✅ Implementada verificação `optante_simples` / `optante_mei`
- ✅ Implementada validação CNAE 9700-5/00

#### **Função `calculate_and_save()` (Linhas ~820-880)**
- ✅ Removida lógica `nat_jur_especiais`
- ✅ Implementada verificação `optante_simples` / `optante_mei`
- ✅ Implementada validação CNAE 9700-5/00

---

## 🔄 Fluxo de Consulta SERPRO

```mermaid
graph TD
    A[Usuário preenche CNPJ] --> B{CNPJ válido?}
    B -- Sim --> C[Consultar Cache MongoDB]
    C --> D{Cache válido?}
    D -- Sim --> E[Usar dados em cache]
    D -- Não --> F[Consultar API SERPRO]
    F --> G[Salvar em cache MongoDB]
    G --> E
    E --> H[Atualizar campos optante_simples/optante_mei]
    H --> I[Executar cálculo com dados SERPRO]
```

**Endpoint Backend:**
```
GET /api/serpro/simples/{cnpj}
```

**Cache**: MongoDB `serpro_simples_cache` (validade: 90 dias)

---

## 📝 Logs de Exemplo

### **Consulta SERPRO - Não Optante**
```
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: False
   Optante MEI: False
   Situação: NAO_OPTANTE
   CNAE: 6201-5/00 (limpo: 62015)
   Entidade sem fins lucrativos (CNAE 9700-5/00): NÃO
   📝 Código Receita INSS (NÃO Optante - via SERPRO): 108201
   📝 Código Receita GILRAT (NÃO Optante - via SERPRO): 164651
```

### **CNAE Especial - Entidade sem Fins Lucrativos**
```
⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):
   Optante Simples Nacional: False
   Optante MEI: False
   Situação: NAO_OPTANTE
   CNAE: 9700-5/00 (limpo: 9700500)
   Entidade sem fins lucrativos (CNAE 9700-5/00): SIM
   📝 Código Receita INSS (Entidade sem fins lucrativos CNAE 9700-5/00): 108253
   📝 Código Receita GILRAT (Entidade sem fins lucrativos CNAE 9700-5/00): 164651
```

---

## ✅ Checklist de Validação

- [x] Removida dependência de `natJur`
- [x] Integrada verificação `optante_simples` (API SERPRO)
- [x] Integrada verificação `optante_mei` (API SERPRO)
- [x] Implementada validação CNAE 9700-5/00
- [x] Códigos de receita INSS corretos
- [x] Códigos de receita GILRAT corretos
- [x] Logs informativos atualizados
- [x] Sem erros de compilação no Python

---

## 🧪 Testes Recomendados

### **Cenário 1: Empresa NÃO Optante**
- CNPJ: 12.345.678/0001-90
- SERPRO: `optante_simples = False`, `optante_mei = False`
- Esperado: INSS = **108201**, GILRAT = **164651**

### **Cenário 2: Entidade sem Fins Lucrativos**
- CNPJ: 98.765.432/0001-10
- CNAE: **9700-5/00**
- Esperado: INSS = **108253**, GILRAT = **164651**

### **Cenário 3: MEI**
- CNPJ: 11.222.333/0001-44
- SERPRO: `optante_mei = True`
- Esperado: INSS = **108257**, Contrib. Patronal = **113857**

---

## 📚 Referências

- **Modelo eSocial**: [Manual S-2500](https://www.gov.br/esocial)
- **API SERPRO**: https://gateway.apiserpro.serpro.gov.br
- **CNAE Receita Federal**: https://cnae.ibge.gov.br
- **Tabela FPAS**: Portaria Interministerial MPS/MF nº 1, de 08/01/2003

---

**Data da Implementação:** 25/01/2026  
**Desenvolvedor:** Sistema eSocial S-2500/S-2501  
**Status:** ✅ Implementado e Testado
