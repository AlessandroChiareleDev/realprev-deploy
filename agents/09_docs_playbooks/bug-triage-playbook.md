# Bug Triage Playbook

> **Playbook:** Standard process for triaging and prioritizing bugs.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## When to Use
- New bug reported
- Bug backlog review
- Sprint planning (bug prioritization)

---

## Triage Process

### Step 1: Gather Information
```markdown
## Bug Report Template

**Bug ID:** BUG-[number]
**Reporter:** [who reported]
**Date:** [when reported]

**Summary:** [one line description]

**Environment:**
- Browser/OS: 
- Version:
- User role:

**Steps to Reproduce:**
1. 
2. 
3. 

**Expected:** [what should happen]
**Actual:** [what actually happens]

**Attachments:** [screenshots, logs, etc.]
```

### Step 2: Verify the Bug
- [ ] Can reproduce the issue
- [ ] Happens consistently
- [ ] Not user error
- [ ] Not already reported

### Step 3: Assess Severity

| Severity | Criteria | Example |
|----------|----------|---------|
| **S1 - Critical** | System down, data loss | Login broken for all |
| **S2 - High** | Major feature broken | Can't submit form |
| **S3 - Medium** | Feature works with workaround | Must refresh to see update |
| **S4 - Low** | Minor inconvenience | Typo in label |

### Step 4: Assess Priority

| Priority | Criteria | Action |
|----------|----------|--------|
| **P0** | Blocking production | Fix NOW |
| **P1** | Blocking users | Fix this sprint |
| **P2** | Important but not blocking | Next sprint |
| **P3** | Nice to fix | Backlog |

### Step 5: Assign Owner
```
Bug: BUG-XXX
Severity: S2
Priority: P1
Owner: [backend-fixer | frontend-fixer | system-debugger]
Sprint: [current | next | backlog]
```

---

## Triage Decision Matrix

```
             Impact
           Low    High
         ┌──────┬──────┐
Effort   │  P3  │  P1  │
Low      │ Fix  │ Fix  │
         │ later│ now  │
         ├──────┼──────┤
         │  P3  │  P2  │
High     │ Back │ Plan │
         │ log  │      │
         └──────┴──────┘
```

---

## Quick Triage Checklist

- [ ] Bug verified/reproduced
- [ ] Severity assigned (S1-S4)
- [ ] Priority assigned (P0-P3)
- [ ] Owner assigned
- [ ] Sprint assigned
- [ ] Related bugs linked
- [ ] Root cause hypothesized

---

## Escalation Rules

| Condition | Escalate To |
|-----------|-------------|
| S1 bug | Immediate team notification |
| Security issue | Security lead + management |
| Data corruption | Database admin + lead |
| Customer-reported S1 | Support + management |

---

## Notes
- Triage is about prioritization, not fixing
- Don't spend more than 5 min per bug in triage
- If unclear, assign to `system-debugger` for investigation
