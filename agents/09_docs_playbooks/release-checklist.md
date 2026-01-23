# Release Checklist

> **Playbook:** Complete checklist for releasing a new version to production.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## When to Use
- Before any production release
- After sprint completion
- For hotfix deployments

---

## Pre-Release (T-1 Day)

### Code Freeze
- [ ] Feature freeze announced
- [ ] All PRs merged or deferred
- [ ] Release branch created (if applicable)
- [ ] Version number updated

### Testing
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] E2E tests pass
- [ ] Manual smoke test complete
- [ ] No critical bugs open

### Documentation
- [ ] Release notes written
- [ ] CHANGELOG updated
- [ ] README updated (if needed)
- [ ] API docs updated (if changed)

### Dependencies
- [ ] No security vulnerabilities
- [ ] Dependencies up to date
- [ ] Lock files committed

---

## Release Day (Morning)

### Final Checks
- [ ] Git is clean (no uncommitted changes)
- [ ] On correct branch
- [ ] Tests pass one more time
- [ ] Team notified of release

### Build & Tag
```bash
# Version tag
git tag -a vX.Y.Z -m "Release X.Y.Z"
git push origin vX.Y.Z

# Build
npm run build  # or docker build
```

- [ ] Build completes without errors
- [ ] Build artifacts created
- [ ] Tag pushed to remote

---

## Staging Deployment

### Deploy to Staging
- [ ] Deploy to staging environment
- [ ] Verify deployment successful
- [ ] Check logs for errors

### Staging Verification
- [ ] Login works
- [ ] Core flow works (Steps 1-8)
- [ ] Data saves correctly
- [ ] No console errors
- [ ] Performance acceptable

### Go/No-Go Decision
```
Staging Status: [ ] PASS  [ ] FAIL

If PASS → Continue to production
If FAIL → Document issues, abort release
```

---

## Production Deployment

### Pre-Deploy
- [ ] Backup database
- [ ] Notify stakeholders
- [ ] Have rollback ready

### Deploy
```bash
# Docker
docker-compose -f docker-compose.prod.yml up -d --build

# Or manual
[deployment commands]
```

- [ ] Deployment command executed
- [ ] No errors during deploy
- [ ] Services started

### Post-Deploy Verification
- [ ] Application accessible
- [ ] Login works
- [ ] Core flow works
- [ ] Check error logs (should be clean)
- [ ] Check metrics/monitoring

---

## Post-Release

### Monitoring (First 30 Minutes)
- [ ] Watch error logs
- [ ] Check performance metrics
- [ ] Monitor user reports
- [ ] No spike in errors

### Communication
- [ ] Team notified of successful release
- [ ] Stakeholders notified
- [ ] Release notes published

### Cleanup
- [ ] Merge release branch back to main (if applicable)
- [ ] Close release milestone
- [ ] Archive release artifacts

---

## Rollback Procedure

### If Issues Found

1. **Assess severity**
   - Critical → Immediate rollback
   - High → Fix forward if quick, else rollback
   - Medium/Low → Document, fix in next release

2. **Execute Rollback**
```bash
# Docker
docker-compose down
git checkout v[previous]
docker-compose up -d --build

# Or restore from backup
[restore commands]
```

3. **Verify Rollback**
- [ ] Previous version running
- [ ] Application works
- [ ] Data intact

4. **Post-Mortem**
- [ ] Document what happened
- [ ] Root cause identified
- [ ] Prevention plan created

---

## Release Notes Template

```markdown
# Release vX.Y.Z - [Date]

## 🚀 New Features
- Feature 1: Description
- Feature 2: Description

## 🐛 Bug Fixes
- Fixed: Description (#issue)
- Fixed: Description (#issue)

## 📈 Improvements
- Improved: Description
- Optimized: Description

## ⚠️ Breaking Changes
- Change: What users need to update

## 🔧 Technical Changes
- Updated dependency X to version Y
- Refactored module Z

## 📋 Known Issues
- Issue: Description (workaround if any)

## 🙏 Contributors
- @contributor1
- @contributor2
```

---

## Emergency Hotfix Checklist

For critical production issues:

- [ ] Issue confirmed and documented
- [ ] Hotfix branch created from production tag
- [ ] Fix implemented (minimal change)
- [ ] Tests pass
- [ ] Code reviewed (even if quick)
- [ ] Deploy to staging
- [ ] Verify fix
- [ ] Deploy to production
- [ ] Verify in production
- [ ] Merge hotfix back to main
- [ ] Post-mortem scheduled

---

## Notes
- Never release on Friday (unless emergency)
- Always have rollback plan
- Monitor closely after release
- Celebrate successful releases 🎉
- Document issues for next time
