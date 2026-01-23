# Government Document Review Playbook

> **Playbook:** Standard process for reviewing official government documents and extracting implementation requirements.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## When to Use
- New government document released
- Version update of existing document
- Implementing new compliance requirement
- Audit preparation

---

## Document Review Process

### Step 1: Document Intake
```markdown
## Document Intake Checklist

**Document:**
- Name: [official name]
- Type: [Layout / Manual / Portaria / IN / etc.]
- Version: [version number]
- Date: [publication date]
- Source: [URL]

**Verification:**
- [ ] Downloaded from official gov.br source
- [ ] Latest version confirmed
- [ ] File integrity verified
- [ ] Saved to /docs folder
```

### Step 2: Initial Assessment
```markdown
## Document Assessment

**Scope:**
- Total pages: [X]
- Relevant sections: [list]
- Estimated review time: [hours]

**Impact Assessment:**
- [ ] New requirements
- [ ] Changed requirements  
- [ ] Removed requirements
- [ ] No changes (version only)

**Priority:**
- [ ] P0 - Breaks current implementation
- [ ] P1 - Required for next release
- [ ] P2 - Can wait for future release
```

### Step 3: Detailed Review

For each section:
```markdown
## Section Review: [Section Name]

**Page(s):** [X-Y]

**Rules Found:**
1. [Rule 1]
2. [Rule 2]

**Changes from Previous Version:**
- Added: [new rules]
- Changed: [modified rules]
- Removed: [deleted rules]

**Implementation Impact:**
- Files affected: [list]
- Effort estimate: [hours]
```

### Step 4: Requirements Extraction
Use this template for each requirement:
```markdown
## REQ-[ID]: [Short Name]

**Source:** [Document], Section [X], Page [Y]

**Original Text:**
> "[exact Portuguese quote]"

**Requirement:**
[Clear technical requirement in Portuguese/English]

**Acceptance Criteria:**
- [ ] Criteria 1
- [ ] Criteria 2

**Implementation Notes:**
[Technical guidance]

**Test Cases:**
- TC-001: [test scenario]
```

### Step 5: Output Documentation
Create final deliverables:
- [ ] Requirements document
- [ ] Change summary
- [ ] Implementation plan

---

## Review Checklist

### Before Starting
- [ ] Official document confirmed
- [ ] Latest version verified
- [ ] Previous version available (for comparison)
- [ ] Review time allocated

### During Review
- [ ] Quote original text exactly
- [ ] Note page/section references
- [ ] Flag ambiguities
- [ ] Mark questions for follow-up

### After Review
- [ ] All sections reviewed
- [ ] Requirements extracted
- [ ] Ambiguities documented
- [ ] Implementation impact assessed
- [ ] Stakeholders notified

---

## Version Comparison Template

```markdown
## Version Comparison

**Old Version:** [X.X]
**New Version:** [Y.Y]

### Added Rules
| Rule | Section | Impact |
|------|---------|--------|
| [rule] | [section] | [high/medium/low] |

### Changed Rules
| Rule | Old | New | Impact |
|------|-----|-----|--------|
| [rule] | [old text] | [new text] | [impact] |

### Removed Rules
| Rule | Section | Impact |
|------|---------|--------|
| [rule] | [section] | [impact] |

### No Change
- [list of unchanged sections]
```

---

## Common Document Types

| Type | Focus | Output |
|------|-------|--------|
| **Layout** | XML structure | Schema validation rules |
| **MOS** | Business rules | Requirements |
| **Nota Técnica** | Updates | Change list |
| **Tabelas** | Reference data | Lookup tables |
| **FAQ** | Clarifications | Edge cases |

---

## Handoff Process

After review, hand off to:

```
gov-doc-hunter → gov-rule-analyst → requirements-translator
     ↓                  ↓                    ↓
  Document          Rules              Requirements
  Package           Analysis            Document
```

---

## Notes
- Government documents are the source of truth
- Always quote exactly, don't paraphrase
- When ambiguous, document both interpretations
- Keep all versions archived
- Track changes between versions
