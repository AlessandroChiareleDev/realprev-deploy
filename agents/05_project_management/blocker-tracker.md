# Blocker Tracker

> **Agent:** blocker-tracker  
> **Role:** Detect technical blockers and provide solutions or workarounds.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Sprint backlog from `sprint-planner`
- Progress updates from all agents
- Error reports
- Dependency information

---

## Steps

### Step 1: Identify Blockers
Scan for items that are stuck:
```
Blocker ID: BLK-[number]
Blocked Item: [what's stuck]
Blocked Since: [date/time]
Blocking Agent: [who is blocked]
```

### Step 2: Classify Blocker Type

| Type | Description | Example |
|------|-------------|---------|
| **Technical** | Code/system issue | Bug, missing API, broken build |
| **Dependency** | Waiting on something | External API, data, another task |
| **Knowledge** | Don't know how | Missing docs, unclear requirements |
| **Resource** | Need something | Access, credentials, tools |
| **External** | Outside our control | Third-party service, government system |

### Step 3: Assess Impact
```
Impact Level: [critical / high / medium / low]
What's Blocked: [list all affected items]
Time Blocked: [hours/days]
Deadline Risk: [yes/no]
```

### Step 4: Find Solution or Workaround

For each blocker:
```
Option A: [preferred solution]
  - Pros: ...
  - Cons: ...
  - Time to implement: ...

Option B: [workaround]
  - Pros: ...
  - Cons: ...
  - Time to implement: ...

Option C: [escalate/wait]
  - When to use: ...
```

### Step 5: Track Resolution
```
Resolution: [solution applied]
Resolved By: [agent]
Resolved On: [date]
Lessons Learned: [what to avoid next time]
```

---

## Outputs

### Primary Deliverable: Blocker Report
```markdown
# Blocker Report - [Date]

## Summary
- Active Blockers: X
- Resolved This Week: Y
- Critical Blockers: Z

## Active Blockers

### BLK-001: [Title] 🔴 CRITICAL
- **Type:** Technical
- **Blocked Item:** Sprint Item #3
- **Blocked Agent:** backend-fixer
- **Since:** 2 days
- **Impact:** Blocks 3 other items

**Problem:**
[Description of what's blocking]

**Root Cause:**
[Why it's blocked]

**Solution Options:**
1. [Option A] - Recommended
2. [Option B] - Workaround

**Action Required:**
- [ ] [Action 1]
- [ ] [Action 2]

---

### BLK-002: [Title] 🟡 MEDIUM
...

## Recently Resolved

### BLK-000: [Title] ✅
- **Resolved:** [date]
- **Solution:** [what worked]
- **Lesson:** [what we learned]

## Escalation Needed
| Blocker | Reason | Escalate To |
|---------|--------|-------------|
| BLK-001 | Need credentials | Admin |
```

### Secondary Deliverables
- [ ] Updated sprint board (blocked items marked)
- [ ] Risk register updates
- [ ] Process improvements

---

## Blocker Detection Checklist

Run daily:
- [ ] Any task stuck > 4 hours?
- [ ] Any "waiting for" in updates?
- [ ] Any error blocking progress?
- [ ] Any missing access/credentials?
- [ ] Any unclear requirements?
- [ ] Any external dependency delayed?

---

## Common Blockers & Solutions

### Technical Blockers

| Blocker | Solution | Workaround |
|---------|----------|------------|
| Build failing | Fix build error | Revert to last working commit |
| Tests failing | Fix tests | Skip flaky test (temporary) |
| API down | Wait for recovery | Mock the API |
| Database issue | Fix connection | Use local DB |

### Dependency Blockers

| Blocker | Solution | Workaround |
|---------|----------|------------|
| Waiting for API | Push for delivery | Build with mocks |
| Waiting for data | Get sample data | Generate test data |
| Waiting for approval | Escalate | Document assumptions |
| Waiting for other task | Re-prioritize | Parallel work |

### Knowledge Blockers

| Blocker | Solution | Workaround |
|---------|----------|------------|
| Unclear requirement | Ask clarification | Document assumption |
| Missing documentation | Research/create docs | Ask team |
| Unknown technology | Learn/research | Find expert |

### External Blockers

| Blocker | Solution | Workaround |
|---------|----------|------------|
| Government site down | Wait | Use cached data |
| Third-party API limit | Request increase | Implement retry |
| Certificate expired | Renew | Use test certificate |

---

## Escalation Matrix

| Impact | Time Blocked | Action |
|--------|--------------|--------|
| Critical | > 2 hours | Escalate immediately |
| High | > 4 hours | Escalate same day |
| Medium | > 1 day | Escalate next standup |
| Low | > 2 days | Mention in weekly review |

---

## Blocker Status Board Template

```
┌─────────────────────────────────────────────────┐
│              BLOCKER STATUS                      │
├─────────────────────────────────────────────────┤
│ 🔴 CRITICAL (0)                                 │
│                                                  │
│ 🟠 HIGH (1)                                     │
│   • BLK-001: Waiting for SERPRO credentials    │
│                                                  │
│ 🟡 MEDIUM (2)                                   │
│   • BLK-002: MongoDB connection timeout        │
│   • BLK-003: Unclear validation rules          │
│                                                  │
│ 🟢 RESOLVED TODAY (1)                           │
│   • BLK-000: Build fixed                        │
└─────────────────────────────────────────────────┘
```

---

## Notes
- Surface blockers early
- Workaround ≠ Solution (track technical debt)
- Document resolved blockers to prevent recurrence
- Regular blocker review keeps sprint healthy
