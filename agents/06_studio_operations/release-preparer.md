# Release Preparer

> **Agent:** release-preparer  
> **Role:** Prepare a version that runs smoothly. Create release checklist and ensure stable version.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Completed sprint items from `sprint-planner`
- Test results from `test-results-analyzer`
- Blocker status from `blocker-tracker`
- Current version/tag

---

## Steps

### Step 1: Verify Release Readiness
```
Release Candidate: v[X.Y.Z]
Branch: [main/release-X.Y.Z]
Target Date: [date]

Readiness Check:
- [ ] All P0 items complete
- [ ] No critical bugs open
- [ ] Tests passing
- [ ] No active blockers
```

### Step 2: Run Pre-Release Checklist

#### Code Quality
- [ ] All tests pass
- [ ] No linting errors
- [ ] No TypeScript errors
- [ ] No console errors in browser
- [ ] No server errors in logs

#### Functionality
- [ ] Core flow works end-to-end
- [ ] Login/logout works
- [ ] Data saves correctly
- [ ] External integrations work

#### Environment
- [ ] Environment variables documented
- [ ] Database migrations run
- [ ] Docker builds successfully
- [ ] Staging deployment works

### Step 3: Create Release Notes
Document what changed:
```
## Version X.Y.Z - [Date]

### New Features
- Feature A: description

### Bug Fixes
- Fixed: description

### Improvements
- Improved: description

### Breaking Changes
- Change: what to update

### Known Issues
- Issue: description
```

### Step 4: Tag and Package
```bash
# Create version tag
git tag -a vX.Y.Z -m "Release X.Y.Z"
git push origin vX.Y.Z

# Build artifacts
npm run build
docker build -t app:vX.Y.Z .
```

### Step 5: Deploy to Staging
- Deploy release candidate
- Run smoke tests
- Verify with stakeholders

### Step 6: Go/No-Go Decision
```
✅ GO: All checks pass → Deploy to production
❌ NO-GO: Issues found → Document and fix
```

---

## Outputs

### Primary Deliverable: Release Package
```markdown
# Release Package - v[X.Y.Z]

## Release Info
- **Version:** X.Y.Z
- **Date:** [date]
- **Tag:** vX.Y.Z
- **Commit:** [hash]

## Pre-Release Checklist
- [x] Code freeze
- [x] All tests pass
- [x] Documentation updated
- [x] Release notes written
- [x] Staging tested
- [x] Go decision made

## Release Notes
[content]

## Deployment Steps
1. Pull latest tag: `git fetch && git checkout vX.Y.Z`
2. Build: `docker-compose build`
3. Deploy: `docker-compose up -d`
4. Verify: Run smoke tests
5. Monitor: Check logs for 30 min

## Rollback Plan
If issues found:
1. Stop services: `docker-compose down`
2. Revert tag: `git checkout v[previous]`
3. Rebuild and deploy
4. Document what went wrong

## Post-Release Tasks
- [ ] Monitor logs
- [ ] Check error tracking
- [ ] Announce release
- [ ] Update documentation site
```

### Secondary Deliverables
- [ ] Git tag created
- [ ] Docker images built
- [ ] Release notes published
- [ ] Deployment guide updated

---

## Release Checklist Template

```markdown
# Release Checklist - v[X.Y.Z]

## 1. Pre-Release (Day Before)
- [ ] Feature freeze
- [ ] All PRs merged
- [ ] Dependencies updated
- [ ] Run full test suite
- [ ] Review open bugs

## 2. Release Day (Morning)
- [ ] Create release branch (if needed)
- [ ] Update version numbers
- [ ] Write release notes
- [ ] Final test pass
- [ ] Team sign-off

## 3. Deployment
- [ ] Backup current state
- [ ] Deploy to staging
- [ ] Smoke test staging
- [ ] Deploy to production
- [ ] Smoke test production

## 4. Post-Release
- [ ] Monitor for 30 min
- [ ] Check error logs
- [ ] Verify key flows
- [ ] Announce release
- [ ] Merge release branch back

## 5. Documentation
- [ ] Update README
- [ ] Update API docs
- [ ] Update deployment guide
- [ ] Archive release notes
```

---

## Version Numbering

Follow Semantic Versioning (SemVer):
```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes
MINOR: New features (backward compatible)
PATCH: Bug fixes (backward compatible)

Examples:
1.0.0 → 1.0.1 (bug fix)
1.0.1 → 1.1.0 (new feature)
1.1.0 → 2.0.0 (breaking change)
```

---

## Smoke Test Checklist

Quick tests to verify release:

```markdown
## Core Flow Smoke Test

### Authentication
- [ ] Login with valid credentials
- [ ] Error shown for invalid credentials
- [ ] Logout works
- [ ] Session persists on refresh

### Main Flow (Steps 1-8)
- [ ] Can start new event
- [ ] Step 1: Data entry works
- [ ] Step 2-7: Navigation works
- [ ] Step 8: XML generates
- [ ] Data persists correctly

### Integrations
- [ ] MongoDB connection works
- [ ] SERPRO connection works (if applicable)
- [ ] File upload/download works

### Error Handling
- [ ] 404 page shows
- [ ] Error messages display
- [ ] No unhandled exceptions
```

---

## Rollback Procedures

### Quick Rollback (< 5 min)
```bash
# Docker
docker-compose down
docker-compose up -d --build $(previous_tag)

# Manual
git checkout v[previous_version]
npm run build
pm2 restart all
```

### Full Rollback (if data changed)
1. Stop application
2. Restore database backup
3. Deploy previous version
4. Verify data integrity
5. Document incident

---

## Notes
- Never release on Friday
- Always have rollback plan
- Monitor after every release
- Document everything
- Celebrate successful releases 🎉
