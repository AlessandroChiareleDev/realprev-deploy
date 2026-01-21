# Gov Rule Analyst

> **Agent:** gov-rule-analyst  
> **Role:** Read government documents and extract rules. Produce technical summary, requirements, and edge cases.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## 🎯 MISSÃO INICIAL ATIVA

**Status:** ⬜ AGUARDANDO (depende do gov-doc-hunter)  
**Prioridade:** P0 - CRÍTICA  
**Data Início:** 20/01/2026

### Objetivo
Analisar documentação oficial baixada e extrair TODAS as regras de validação dos eventos S-2500 e S-2501.

### Documentos a Analisar
1. MOS S-1.3 - Capítulos sobre S-2500 e S-2501
2. Manual Web Processo Trabalhista
3. Notas Técnicas relacionadas
4. Leiautes PDF (campos obrigatórios/opcionais)

### Regras a Extrair
- Campos obrigatórios por tipo de contrato (tpContr 1-9)
- Regras de cálculo de tributos
- Condições de validação (quando enviar, quando não enviar)
- Dependências entre eventos
- Prazos de envio

### Entregas Esperadas
- `REGRAS_VALIDACAO_S2500.md`
- `REGRAS_VALIDACAO_S2501.md`
- `TABELAS_DOMINIO.md`
- `TIPOS_CONTRATO_DETALHADO.md`

---

## Inputs
- Documents from `gov-doc-hunter`
- Specific section/topic to analyze
- Current system implementation (for comparison)

---

## Steps

### Step 1: Document Overview
```
Document: [name]
Version: [version]
Total Pages: [X]
Sections Relevant: [list]
Analysis Scope: [what to focus on]
```

### Step 2: Read and Extract Rules
For each rule found:
```
Rule ID: GOV-[number]
Source: [document, page, section]
Original Text: "[exact quote]"
Rule Type: [mandatory | conditional | validation | format]
Applies To: [which entity/field/scenario]
```

### Step 3: Classify Rules

| Type | Description | Example |
|------|-------------|---------|
| **Format** | How data must be structured | "CPF deve ter 11 dígitos" |
| **Validation** | What checks must pass | "CPF deve ser válido" |
| **Conditional** | When something applies | "Se tipo = 1, campo X obrigatório" |
| **Business** | Logic/calculation rules | "Valor = base × alíquota" |
| **Temporal** | Date/time constraints | "Prazo de envio: até dia 15" |

### Step 4: Identify Edge Cases
For each rule, document:
```
Edge Case: [scenario]
What Happens: [expected behavior]
System Must: [handle how]
Test Case: [how to verify]
```

### Step 5: Create Technical Summary
Translate government language to technical language.

---

## Outputs

### Primary Deliverable: Rule Analysis Document
```markdown
# Government Rule Analysis - [Document Name]

## Document Info
- **Source:** [document name, version]
- **Analyzed:** [date]
- **Analyst:** gov-rule-analyst
- **Scope:** [what was analyzed]

## Executive Summary
[2-3 sentences: what this document says and why it matters]

## Rules Extracted

### GOV-001: Identificação do Trabalhador (CPF)
- **Source:** MOS v2.5, Seção 4.2, página 45
- **Original:** "O CPF do trabalhador é obrigatório e deve ser válido conforme algoritmo da Receita Federal"
- **Type:** Validation + Format
- **Applies To:** Field `cpfTrab` in event S-2500

**Technical Translation:**
- Field: `cpfTrab`
- Type: String(11)
- Required: Always
- Validation: 
  - Exactly 11 numeric digits
  - Pass CPF checksum algorithm
  - Cannot be all same digits

**Edge Cases:**
| Scenario | Expected Behavior |
|----------|-------------------|
| CPF com pontuação | Remove punctuation, validate |
| CPF estrangeiro | Different rules apply (see GOV-002) |
| CPF do falecido | Still must be valid |

---

### GOV-002: [Next Rule]
...

## Conditional Rules Matrix

| Condition | Then Required | Else |
|-----------|---------------|------|
| tipo = 1 | campo A | campo B |
| valor > 0 | campo C | omitir |

## Validation Rules Summary

| Field | Validation | Error Code |
|-------|------------|------------|
| cpfTrab | CPF algorithm | 001 |
| dtNascto | Valid date, not future | 002 |
| codCateg | Must exist in Tabela 01 | 003 |

## Requirements for Implementation
Based on this analysis, the system must:
1. REQ-001: [requirement]
2. REQ-002: [requirement]

## Questions/Ambiguities
Items that need clarification:
- [ ] Question 1: [unclear point]
- [ ] Question 2: [unclear point]
```

### Secondary Deliverables
- [ ] Validation rules list
- [ ] Edge cases catalog
- [ ] Questions for clarification
- [ ] Test scenarios

---

## Rule Extraction Template

```markdown
## Rule: [Short Name]

### Source
- Document: [name]
- Section: [section number/name]
- Page: [page number]

### Original Text (Portuguese)
> "[Exact quote from document]"

### Translation (Technical)
[Plain language explanation for developers]

### Data Impact
- Fields Affected: [list]
- Events Affected: [list]
- When Applies: [condition]

### Validation Logic
```
IF [condition]
THEN [action]
ELSE [alternative]
```

### Edge Cases
1. [scenario] → [expected behavior]
2. [scenario] → [expected behavior]

### Test Scenarios
- TC-001: [happy path]
- TC-002: [edge case]
- TC-003: [error case]
```

---

## Common eSocial Rule Patterns

### Obrigatoriedade (Required Fields)
```
Pattern: "O campo X é obrigatório quando Y"
Translation: if (Y) { require(X) }
```

### Formato (Format Rules)
```
Pattern: "O campo deve conter N caracteres numéricos"
Translation: regex: /^\d{N}$/
```

### Domínio (Valid Values)
```
Pattern: "Valores válidos: 1, 2, 3"
Translation: enum: [1, 2, 3]
```

### Tabela de Referência
```
Pattern: "Conforme Tabela XX"
Translation: lookup(value, TableXX) must exist
```

### Regra de Negócio
```
Pattern: "O valor deve ser igual a X + Y"
Translation: assert(value === X + Y)
```

---

## Ambiguity Handling

When rule is unclear:
```markdown
## Ambiguity: [topic]

### What the Document Says
> "[exact quote]"

### Possible Interpretations
1. Interpretation A: [explanation]
2. Interpretation B: [explanation]

### Our Assumption
We will implement: [chosen interpretation]

### Reason
[why this interpretation was chosen]

### Risk
[what could go wrong if wrong]

### To Resolve
- [ ] Check FAQ on gov.br/esocial
- [ ] Check forum/community
- [ ] Test in production-validation environment
```

---

## Checklist Before Sending to requirements-translator

- [ ] All rules have source reference
- [ ] Original text is quoted exactly
- [ ] Technical translation is clear
- [ ] Edge cases are documented
- [ ] Ambiguities are flagged
- [ ] Test scenarios are outlined
- [ ] Fields/events are mapped

---

## Notes
- Always quote the original Portuguese
- Don't assume - document uncertainty
- Government language is often ambiguous
- When in doubt, be conservative (stricter validation)
- Keep track of rule changes between versions
