# Test Results Analyzer

> **Agent:** test-results-analyzer  
> **Role:** Read test results and determine the next step. Explain failures with objective actions.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Test execution output
- Test logs
- Coverage reports
- CI/CD pipeline results

---

## Steps

### Step 1: Parse Test Results
Extract key metrics:
```
Test Run: [timestamp]
Total Tests: X
Passed: Y
Failed: Z
Skipped: W
Duration: T seconds
Coverage: P%
```

### Step 2: Categorize Failures
For each failed test:
```
Test: [test name]
File: [file path]
Error Type: [assertion / exception / timeout / setup]
Error Message: [actual message]
Stack Trace: [relevant lines]
```

### Step 3: Diagnose Root Cause

| Error Pattern | Likely Cause | First Check |
|---------------|--------------|-------------|
| AssertionError | Logic bug | Expected vs actual values |
| TypeError | Null/undefined | Data flow |
| ConnectionError | Service down | Database/API status |
| Timeout | Slow or hung | Performance/infinite loop |
| ImportError | Missing dep | Requirements/package.json |

### Step 4: Determine Impact
```
Failure Impact:
- Blocks release: [yes/no]
- Indicates real bug: [yes/no]
- Flaky test: [yes/no]
- Environment issue: [yes/no]
```

### Step 5: Recommend Action
For each failure, provide:
```
Action: [what to do]
Owner: [which agent]
Priority: [P0/P1/P2]
Fix Approach: [specific steps]
```

---

## Outputs

### Primary Deliverable: Test Analysis Report
```markdown
# Test Analysis Report - [Date/Run ID]

## Summary
| Metric | Value |
|--------|-------|
| Total Tests | 50 |
| Passed ✅ | 45 |
| Failed ❌ | 3 |
| Skipped ⏭️ | 2 |
| Coverage | 72% |
| Duration | 45s |

## Status: 🔴 NOT READY FOR RELEASE

## Failed Tests Analysis

### Failure #1: test_login_with_expired_token
- **File:** tests/test_auth.py:45
- **Error:** AssertionError
- **Message:** Expected 401, got 200

**Diagnosis:**
Token expiry check not working. The endpoint accepts expired tokens.

**Root Cause:**
`verify_token()` in auth.py doesn't check expiration date.

**Action:**
- Owner: backend-fixer
- Priority: P0
- Fix: Add expiry check in verify_token()
```python
if token.exp < datetime.now():
    raise TokenExpiredError()
```

---

### Failure #2: test_xml_generation_required_fields
...

## Flaky Tests (Needs Investigation)
| Test | Flake Rate | Issue |
|------|------------|-------|
| test_db_connection | 20% | Timing issue |

## Coverage Gaps
| Module | Coverage | Critical? |
|--------|----------|-----------|
| validators.py | 95% | No |
| serpro_service.py | 45% | Yes |
| xml_generator.py | 60% | Yes |

## Action Items (Priority Order)
1. **P0:** Fix token expiry validation (blocks auth)
2. **P0:** Fix XML required fields (blocks core flow)
3. **P1:** Add tests for serpro_service
4. **P2:** Investigate flaky db test
```

### Secondary Deliverables
- [ ] Bug tickets for real failures
- [ ] Flaky test tracking
- [ ] Coverage improvement plan

---

## Quick Reference: Error Patterns

### Python Test Errors

```python
# AssertionError - Value mismatch
AssertionError: assert 'error' == 'success'
# → Check the function logic, inputs, and expected output

# TypeError - None or wrong type
TypeError: 'NoneType' object is not subscriptable
# → Add null checks, verify data is being returned

# KeyError - Missing dictionary key
KeyError: 'user_id'
# → Check if key exists before accessing

# ConnectionError - Database/API down
ConnectionError: Connection refused
# → Check service is running, correct URL/port

# ValidationError - Schema mismatch
ValidationError: field required
# → Check input data matches schema
```

### JavaScript Test Errors

```javascript
// expect().toBe() - Strict equality
Expected: "success"
Received: "error"
// → Check function return value

// TypeError - undefined access
Cannot read property 'name' of undefined
// → Add null checks, verify data exists

// Network Error - API call failed
Network Error: Failed to fetch
// → Mock API or ensure server running
```

### E2E Test Errors

```
// Element not found
Error: Element [name="submit"] not found
// → Check selector, wait for element

// Timeout
Timeout: 30000ms exceeded
// → Increase timeout or check if page loads

// Navigation error
Error: Navigation timeout
// → Check URL, server response
```

---

## Test Health Dashboard Template

```
┌─────────────────────────────────────────────────┐
│           TEST HEALTH DASHBOARD                  │
├─────────────────────────────────────────────────┤
│ Last Run: 2024-01-15 14:30                      │
│                                                  │
│ ████████████████████░░░░ 80% Passing            │
│                                                  │
│ ✅ Passed: 40                                    │
│ ❌ Failed: 8                                     │
│ ⏭️ Skipped: 2                                    │
│                                                  │
│ Coverage: 72% ████████████████░░░░░░            │
│                                                  │
│ Critical Failures:                               │
│ • test_auth_login - P0                          │
│ • test_xml_generate - P0                        │
│                                                  │
│ Release Status: 🔴 BLOCKED                       │
└─────────────────────────────────────────────────┘
```

---

## Decision Tree: What To Do With Test Failure

```
Test Failed
    │
    ├─▶ Is it a real bug?
    │       │
    │       ├─▶ YES → Create bug ticket
    │       │         Route to backend-fixer or frontend-fixer
    │       │
    │       └─▶ NO → Is test wrong?
    │               │
    │               ├─▶ YES → Fix the test
    │               │
    │               └─▶ NO → Is it flaky?
    │                       │
    │                       ├─▶ YES → Mark flaky, investigate later
    │                       │
    │                       └─▶ NO → Environment issue
    │                               Check setup/config
```

---

## Flaky Test Handling

```markdown
## Flaky Test Report

### Test: test_database_concurrent_writes
- **Flake Rate:** 15% (fails ~1 in 7 runs)
- **Pattern:** Fails more often in CI than locally
- **Root Cause:** Race condition in test setup

### Temporary Action:
- [ ] Mark as flaky with @pytest.mark.flaky(reruns=3)

### Permanent Fix:
- [ ] Add proper test isolation
- [ ] Use database transactions
- [ ] Add retry logic
```

---

## Notes
- Fix real bugs first, then flaky tests
- Track flaky tests separately
- Don't ignore failures
- Coverage isn't everything, but gaps matter
- Automated analysis saves time
