# Refactor Safety Playbook

> **Playbook:** Standard process for safe refactoring without breaking the system.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## When to Use
- Before any refactoring work
- When changing shared code
- When modifying integrations
- When updating dependencies

---

## Pre-Refactor Checklist

### Step 1: Define Scope
```markdown
## Refactor Scope

**What:** [what you're changing]
**Why:** [reason for refactor]
**Files Affected:**
- [ ] file1.py
- [ ] file2.jsx

**Modules Affected:**
- [ ] Module A
- [ ] Module B

**External Impact:**
- [ ] API contracts
- [ ] Database schema
- [ ] Configuration
```

### Step 2: Verify Current State
- [ ] All tests pass before starting
- [ ] No pending changes in affected files
- [ ] Understand current behavior completely
- [ ] Document current behavior if not documented

### Step 3: Create Safety Net
- [ ] Tests exist for affected code
- [ ] If no tests, write them FIRST
- [ ] Backup current state (branch/tag)
- [ ] Have rollback plan ready

---

## Refactor Process

### Small Refactor (< 50 lines)
1. Make change
2. Run tests
3. Manual verification
4. Commit

### Medium Refactor (50-200 lines)
1. Create feature branch
2. Make changes incrementally
3. Test after each change
4. Code review
5. Merge

### Large Refactor (> 200 lines)
1. Document plan
2. Break into smaller PRs
3. Feature flag if needed
4. Staged rollout
5. Monitor after deploy

---

## Safety Rules

### DO ✅
- Small, incremental changes
- Test after each change
- Keep commits atomic
- Review diffs before commit
- Update documentation

### DON'T ❌
- Refactor multiple things at once
- Refactor without tests
- Refactor during crunch time
- Skip code review
- Ignore failing tests

---

## Rollback Plan Template

```markdown
## Rollback Plan

**Refactor:** [name]
**Branch:** [branch name]
**Deployed:** [date/time]

**If something breaks:**

1. Identify the issue
2. Decide: fix forward or rollback

**To rollback:**
```bash
git revert [commit-hash]
# or
git checkout [previous-version]
docker-compose up -d --build
```

**Verify rollback:**
- [ ] Previous behavior restored
- [ ] Tests pass
- [ ] Users can work
```

---

## Code Review Checklist for Refactors

- [ ] Same behavior, different code (not new features)
- [ ] All tests pass
- [ ] No new warnings
- [ ] Performance not degraded
- [ ] Documentation updated
- [ ] No unrelated changes

---

## Common Refactor Patterns

| Pattern | When | Risk |
|---------|------|------|
| Rename | Clarity | Low |
| Extract function | Reuse | Low |
| Move file | Organization | Medium |
| Change interface | Better API | High |
| Database migration | Schema fix | Very High |

---

## Notes
- If it ain't broke, think twice before refactoring
- Refactoring is not a feature
- Time-box refactoring efforts
- Celebrate clean code, but prioritize working code
