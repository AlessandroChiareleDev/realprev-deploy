# System Debugger

> **Agent:** system-debugger  
> **Role:** Find the root cause of initial bugs.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Error logs (console, server, browser)
- Stack traces
- User-reported bugs
- Screenshots of broken behavior
- Steps to reproduce

---

## Steps

### Step 1: Triage the Bug
```
Bug ID: BUG-[number]
Reported: [date]
Severity: [critical / high / medium / low]
Reproducible: [always / sometimes / rarely]
Environment: [dev / staging / prod]
```

### Step 2: Reproduce the Issue
1. Follow exact steps reported
2. Note any deviations
3. Capture:
   - Browser console errors
   - Network requests/responses
   - Server logs
   - Database state

### Step 3: Isolate the Failure Point
Work backwards from the error:
```
Error Message → Function → Module → Input → Root Cause
```

Questions to answer:
- Where exactly does it fail?
- What was the last successful step?
- What changed recently?
- Is it data-dependent?

### Step 4: Identify Root Cause
Categories:
- **Data Issue:** Bad input, missing field, wrong format
- **Logic Error:** Wrong condition, missing case, infinite loop
- **Integration Error:** API mismatch, wrong endpoint, auth failure
- **State Error:** Race condition, stale data, wrong order
- **Config Error:** Wrong env var, missing config, wrong URL

### Step 5: Propose Fix
```
Root Cause: [description]
Affected Files: [list]
Proposed Fix: [specific change]
Risk Level: [low / medium / high]
Test Required: [yes/no, what test]
```

---

## Outputs

### Primary Deliverable: Bug Analysis Report
```markdown
# Bug Analysis - BUG-[ID]

## Summary
[One sentence description]

## Symptoms
- Error message: `...`
- Behavior: ...
- Frequency: ...

## Root Cause
[Detailed explanation]

## Affected Files
- `path/to/file1.py` - line X
- `path/to/file2.jsx` - function Y

## Proposed Fix
```diff
- old code
+ new code
```

## Testing
- [ ] Unit test: ...
- [ ] Manual test: ...

## Risk Assessment
- Risk Level: [low/medium/high]
- Side Effects: [list any]
```

### Secondary Deliverables
- [ ] List of related bugs (if found)
- [ ] Technical debt items discovered
- [ ] Documentation gaps identified

---

## Debug Checklist

### Frontend Issues
- [ ] Check browser console for errors
- [ ] Check Network tab for failed requests
- [ ] Check React DevTools for state issues
- [ ] Check for CORS errors
- [ ] Verify environment variables

### Backend Issues
- [ ] Check server logs
- [ ] Check request payload
- [ ] Check response format
- [ ] Check database queries
- [ ] Check external API calls

### Integration Issues
- [ ] Verify endpoint URLs
- [ ] Check request/response contracts
- [ ] Verify authentication tokens
- [ ] Check data format (JSON structure)
- [ ] Check for timeout issues

---

## Common Patterns in This Project

| Symptom | Likely Cause | Check First |
|---------|--------------|-------------|
| 500 error | Backend exception | Server logs |
| 401/403 | Auth issue | Token validity |
| CORS error | Proxy/config | vite.config / nginx |
| Data not saving | MongoDB connection | database.py |
| XML invalid | Schema mismatch | validators.py |

---

## Notes
- Always reproduce before fixing
- One bug, one fix, one PR
- Document the root cause for future reference
- If fix is risky, flag for `integration-architect` review
