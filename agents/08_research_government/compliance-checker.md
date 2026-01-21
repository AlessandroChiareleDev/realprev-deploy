# Compliance Checker

> **Agent:** compliance-checker  
> **Role:** Ensure system adheres to government rules. Produce compliance checklist and identify gaps.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Rules from `gov-rule-analyst`
- Current system implementation
- Test results from `test-results-analyzer`
- Previous compliance audits (if any)

---

## Steps

### Step 1: Create Compliance Matrix
Map rules to implementation:
```
| Rule ID | Rule Summary | Implemented? | File/Module | Test? |
|---------|--------------|--------------|-------------|-------|
| GOV-001 | CPF validation | Yes | validators.py | Yes |
| GOV-002 | Date format | Partial | schemas.py | No |
```

### Step 2: Audit Each Rule

For each rule:
```
Rule ID: [GOV-XXX]
Rule: [summary]

Implementation Check:
- [ ] Code exists for this rule
- [ ] Logic matches rule exactly
- [ ] Edge cases handled
- [ ] Error messages correct

Test Check:
- [ ] Unit test exists
- [ ] Integration test exists
- [ ] Test covers edge cases
```

### Step 3: Identify Gaps
```
Gap ID: GAP-[number]
Rule: [which rule]
Gap Type: [not implemented | partial | wrong | no test]
Severity: [critical | high | medium | low]
Impact: [what could go wrong]
```

### Step 4: Risk Assessment
```
Compliance Score: X%
Critical Gaps: Y
High-Risk Areas: [list]
Audit Status: [pass | conditional | fail]
```

### Step 5: Create Action Plan
Prioritize fixes for compliance.

---

## Outputs

### Primary Deliverable: Compliance Report
```markdown
# Compliance Audit Report

## Audit Info
- **Date:** [date]
- **Auditor:** compliance-checker
- **Scope:** [what was audited]
- **Reference Documents:** [list]

## Executive Summary
- **Overall Compliance:** X%
- **Critical Gaps:** Y
- **Status:** 🔴 NOT COMPLIANT / 🟡 CONDITIONAL / 🟢 COMPLIANT

## Compliance Matrix

### Event S-2500 Rules
| Rule | Description | Status | Evidence |
|------|-------------|--------|----------|
| GOV-001 | CPF validation | ✅ Pass | validators.py:45 |
| GOV-002 | Date format | ⚠️ Partial | schemas.py:22 |
| GOV-003 | Required fields | ❌ Fail | Not implemented |

### Event S-2501 Rules
| Rule | Description | Status | Evidence |
|------|-------------|--------|----------|
| ... | ... | ... | ... |

## Gap Analysis

### GAP-001: Missing Required Field Validation
- **Rule:** GOV-003
- **Severity:** 🔴 Critical
- **Current State:** Field `codCateg` not validated against Tabela 01
- **Required State:** Must validate value exists in official table
- **Impact:** XML rejected by eSocial

**Fix Required:**
```python
# Add to validators.py
def validate_cod_categ(value):
    return value in TABELA_01_VALUES
```

---

### GAP-002: Partial Date Validation
- **Rule:** GOV-002
- **Severity:** 🟡 High
- **Current State:** Date format checked, but not business rules
- **Required State:** Date cannot be in future, must be after 1900
- **Impact:** Invalid data accepted

---

## Test Coverage for Compliance

| Rule Area | Unit Tests | Integration Tests | Status |
|-----------|------------|-------------------|--------|
| Identification | 5/5 | 2/3 | 🟡 |
| Dates | 2/4 | 0/2 | 🔴 |
| Values | 3/3 | 1/1 | 🟢 |

## Risk Assessment

### High-Risk Areas
1. **XML Generation** - 3 gaps, could cause rejection
2. **Date Handling** - 2 gaps, edge cases not covered
3. **Table Lookups** - Tables may be outdated

### Compliance Risk Score
```
Low Risk    [====      ] 40%
Medium Risk [======    ] 60%
High Risk   [========  ] 80%  ← Current
Critical    [==========] 100%
```

## Action Plan

### Immediate (This Sprint)
| # | Gap | Action | Owner | Due |
|---|-----|--------|-------|-----|
| 1 | GAP-001 | Implement table validation | backend-fixer | Day 2 |
| 2 | GAP-002 | Add date business rules | backend-fixer | Day 3 |

### Short-term (Next Sprint)
| # | Gap | Action | Owner |
|---|-----|--------|-------|
| 3 | GAP-003 | Add integration tests | test-writer |

### Long-term (Backlog)
| # | Item | Priority |
|---|------|----------|
| 4 | Automated compliance check | P2 |

## Compliance Certification
- [ ] All critical gaps resolved
- [ ] All high gaps resolved or mitigated
- [ ] Tests exist for all rules
- [ ] XML passes eSocial validation
- [ ] Production-validation environment tested
```

### Secondary Deliverables
- [ ] Gap tracking list
- [ ] Fix verification checklist
- [ ] Updated compliance matrix

---

## Compliance Checklist Template

```markdown
## Compliance Checklist - [Event/Feature]

### Documentation
- [ ] Rules documented
- [ ] Source documents archived
- [ ] Version tracked

### Implementation
- [ ] All required fields implemented
- [ ] All validations implemented
- [ ] All business rules implemented
- [ ] Error messages match government specs

### Testing
- [ ] Unit tests for each rule
- [ ] Integration tests for flow
- [ ] Edge cases tested
- [ ] Negative tests (invalid data)

### Validation
- [ ] XML schema validation passes
- [ ] Business rule validation passes
- [ ] Tested against eSocial environment

### Sign-off
- [ ] Developer verified
- [ ] Tester verified
- [ ] Compliance audit passed
```

---

## Severity Definitions

| Severity | Definition | Action |
|----------|------------|--------|
| 🔴 Critical | Will cause rejection by eSocial | Fix immediately |
| 🟠 High | May cause rejection in some cases | Fix this sprint |
| 🟡 Medium | Data quality issue | Fix next sprint |
| 🟢 Low | Minor issue, not blocking | Backlog |

---

## Common Compliance Issues

| Issue | Detection | Fix |
|-------|-----------|-----|
| Missing required field | XML rejected | Add validation |
| Invalid format | XML rejected | Fix formatter |
| Invalid reference | XML rejected | Update tables |
| Business rule violation | XML rejected | Fix logic |
| Outdated schema | XML rejected | Update XSD |

---

## Audit Trail Template

```markdown
## Audit Log

### [Date] - Initial Audit
- Auditor: compliance-checker
- Scope: Full system
- Result: 65% compliant
- Gaps found: 12

### [Date] - Re-audit After Fixes
- Auditor: compliance-checker
- Scope: Previously failed items
- Result: 85% compliant
- Gaps remaining: 4

### [Date] - Final Audit
- Auditor: compliance-checker
- Scope: Full system
- Result: 98% compliant
- Status: APPROVED
```

---

## Notes
- Compliance is non-negotiable for government systems
- Always audit against latest document version
- Keep audit trail for each release
- Re-audit when rules or implementation changes
- Test in production-validation environment before real production
