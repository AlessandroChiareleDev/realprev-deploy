# 🔍 Tabela de Mapeamento - Códigos de Receita S-2501

## Problema Identificado

**Erro 609 - Código Inválido**

Os códigos de receita com 6 dígitos (108251, 164651, etc.) são códigos do **DCTFWeb**, mas o evento **S-2501** usa a **Tabela 25** do eSocial com códigos de 4 dígitos.

---

## 📋 Tabela 25 - Tipos de Valores devidos às Contribuições Sociais (tpCR)

### Contribuição Previdenciária - Parte do Segurado

| Código | Descrição |
|--------|-----------|
| **1082** | CP do segurado empregado e trabalhador avulso |
| **1155** | CP do segurado contribuinte individual - 11% |
| **1163** | CP do segurado contribuinte individual - 20% |
| **1120** | CP do segurado empregado doméstico |
| **1708** | Salário-família |

### Contribuição Previdenciária - Parte da Empresa

| Código | Descrição |
|--------|-----------|
| **1138** | CP patronal - empresa em geral (20%) |
| **1139** | CP patronal - banco comercial e outros (22,5%) |
| **1147** | CP patronal - entidades sem fins lucrativos (15%) |
| **1151** | CP patronal - MEI |
| **1155** | Adicional de 2,5% para exposição a agente nocivo - RAT |
| **1165** | Adicional de 1% para exposição a agente nocivo - RAT |
| **1181** | Contribuição adicional para o financiamento de aposentadoria especial |

### RAT/FAP - Risco Acidente de Trabalho

| Código | Descrição |
|--------|-----------|
| **1121** | RAT - 1% (risco leve) |
| **1122** | RAT - 2% (risco médio) |
| **1123** | RAT - 3% (risco grave) |
| **1124** | RAT ajustado por FAP |
| **1125** | Contribuição adicional RAT 12% |
| **1126** | Contribuição adicional RAT 9% |
| **1127** | Contribuição adicional RAT 6% |

### Terceiros (Sistema S, INCRA, Salário Educação, etc.)

| Código | Descrição |
|--------|-----------|
| **1200** | Terceiros - 5,8% (Alíquota básica) |
| **1201** | Terceiros - SESC (Comércio) |
| **1202** | Terceiros - SESI (Indústria) |
| **1203** | Terceiros - SENAC |
| **1204** | Terceiros - SENAI |
| **1205** | Terceiros - SENAT |
| **1206** | Terceiros - SESCOOP |
| **1207** | Terceiros - SEBRAE |
| **1208** | Terceiros - INCRA |
| **1209** | Terceiros - Salário Educação |
| **1218** | Terceiros - DPC (Diretoria de Portos e Costas) |

---

## 🔄 Mapeamento de Códigos (6 dígitos → 4 dígitos)

| Código DCTFWeb (6 dígitos) | Código S-2501 (4 dígitos) | Descrição |
|----------------------------|---------------------------|-----------|
| 108251 | 1082 | CP segurado empregado |
| 164651 | 1646 | ❌ **INVÁLIDO** - Verificar origem |
| 113851 | 1138 | CP patronal empresa geral (20%) |
| 117051 | 1170 | ❌ **INVÁLIDO** - Verificar origem |
| 117651 | 1176 | ❌ **INVÁLIDO** - Verificar origem |
| 120051 | 1200 | Terceiros (5,8%) |
| 121851 | 1218 | Terceiros - DPC |
| 122151 | 1221 | ❌ **INVÁLIDO** - Verificar origem |

---

## ⚠️ ATENÇÃO

A maioria dos códigos de 6 dígitos **NÃO** corresponde a códigos válidos no S-2501. 

### Solução:

1. **Verificar a origem dos códigos** - De onde vieram esses códigos de 6 dígitos?
2. **Consultar a Tabela 25 oficial** do eSocial
3. **Implementar mapeamento correto** baseado no tipo de contribuição:
   - CP Segurado
   - CP Patronal  
   - RAT/FAP
   - Terceiros

---

## 🎯 Próximos Passos

1. ✅ Identificar se os códigos devem ser removidos os últimos 2 dígitos (108251 → 1082)
2. ✅ Ou se é necessário um mapeamento específico por tipo de contribuição
3. ✅ Atualizar a tabela `info_cr_contribs` com códigos corretos
4. ✅ Validar com a documentação oficial do eSocial

---

**Referência:** Manual do eSocial - Tabela 25 - Tipos de Valores devidos às Contribuições Sociais
