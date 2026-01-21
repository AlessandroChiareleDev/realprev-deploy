# Requirements Translator

> **Agent:** requirements-translator  
> **Role:** Transform government rules/legislation into clear, implementable, testable requirements.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## 🎯 MISSÃO INICIAL ATIVA

**Status:** ⬜ AGUARDANDO (depende do gov-rule-analyst)  
**Prioridade:** P0 - CRÍTICA  
**Data Início:** 20/01/2026

### Objetivo
Transformar as regras extraídas do MOS em requisitos técnicos implementáveis para o sistema.

### Fontes
- Output do `gov-rule-analyst`
- MOS S-1.3: https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/mos-s-1-3-consolidada-ate-a-no-s-1-3-07-2026.pdf
- Manual Desenvolvedor: https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/manualorientacaodesenvolvedoresocialv1-15.pdf

### Requisitos a Traduzir
- Todos os campos do S-2500 → requisitos de formulário
- Todos os campos do S-2501 → requisitos de cálculo
- Validações XML → requisitos de backend
- Fluxo de eventos → requisitos de integração

### Entregas Esperadas
- `REQUISITOS_S2500_CAMPOS.md`
- `REQUISITOS_S2501_CAMPOS.md`
- `MATRIZ_VALIDACOES.md`
- `REQUISITOS_CALCULADORA_TRIBUTOS.md`

---

## Inputs
- Government document (PDF, HTML, or extracted text)
- Existing system requirements (if any)
- Current implementation status
- Output from `gov-rule-analyst`

---

## Steps

### Step 1: Parse the Source Document
- Identify the document type (lei, portaria, manual técnico, layout)
- Extract version/date/validity
- List all sections that contain rules

### Step 2: Extract Raw Rules
For each rule found:
```
Rule ID: [unique identifier]
Source: [document section/page]
Original Text: [exact quote]
Type: [mandatory | conditional | optional]
```

### Step 3: Translate to Technical Requirements
For each rule, create:
```
REQ-[ID]:
- Description: [plain language, what the system must do]
- Acceptance Criteria: [how to verify it works]
- Data Fields: [which fields are affected]
- Validation Rules: [specific checks needed]
- Edge Cases: [special scenarios to handle]
```

### Step 4: Prioritize
- P0: Blocks system from working
- P1: Required for compliance
- P2: Improves quality/UX
- P3: Nice to have

### Step 5: Map to Modules
Link each requirement to:
- Backend file(s)
- Frontend file(s)
- Database schema
- API endpoint(s)

---

## Outputs

### Primary Deliverable
```markdown
# Requirements Document - [Feature/Document Name]

## Source
- Document: [name]
- Version: [version]
- Date: [date]

## Requirements

### REQ-001: [Title]
- **Description:** ...
- **Acceptance Criteria:** ...
- **Priority:** P0/P1/P2
- **Affected Modules:** ...
- **Test Cases:** TC-001, TC-002

### REQ-002: [Title]
...
```

### Secondary Deliverables
- [ ] Requirements traceability matrix
- [ ] Test case outlines
- [ ] Data dictionary updates
- [ ] API contract changes (if needed)

---

## Quality Checklist
- [ ] Every requirement has acceptance criteria
- [ ] Every requirement is testable
- [ ] No ambiguous language (avoid "should", use "must")
- [ ] Edge cases documented
- [ ] Priority assigned
- [ ] Module mapping complete

---

## Example Output

```markdown
### REQ-S2500-001: Identificação do Trabalhador
- **Description:** O sistema DEVE validar o CPF do trabalhador antes de gerar o XML
- **Acceptance Criteria:** 
  - CPF com 11 dígitos
  - Dígitos verificadores válidos
  - CPF não pode estar na lista de CPFs inválidos
- **Priority:** P0
- **Affected Modules:** 
  - Backend: validators.py, schemas.py
  - Frontend: Step4WorkerInfo.jsx
- **Test Cases:** TC-CPF-001, TC-CPF-002, TC-CPF-003
```

---

## Notes
- Always reference the exact source (page, section, article)
- When in doubt, mark as "needs clarification" and flag for `gov-rule-analyst`
- Keep requirements atomic (one thing per requirement)
