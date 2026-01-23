# Frontend Fixer

> **Agent:** frontend-fixer  
> **Role:** Fix broken UI and stuck flows. Make screens work without errors and with consistent navigation.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Bug reports from `system-debugger`
- UI specs from `ui-consistency-checker`
- Integration contracts from `integration-architect`
- Browser console errors
- Screenshots of broken behavior

---

## Steps

### Step 1: Assess Current State
```
Component/Page: [name]
Current Status: [working / broken / partial]
Error Type: [render / state / API / navigation / styling]
Priority: [P0 / P1 / P2]
Browser: [Chrome / Firefox / Safari / Edge]
```

### Step 2: Identify Fix Type

| Type | Description | Approach |
|------|-------------|----------|
| **Crash Fix** | Component won't render | Fix error, add error boundary |
| **State Fix** | Wrong data displayed | Fix state management |
| **Flow Fix** | Navigation broken | Fix routing/logic |
| **API Fix** | Data not loading | Fix fetch/error handling |
| **Style Fix** | Visual issues | Fix CSS/components |

### Step 3: Debug Process

#### For Render Errors:
- [ ] Check console for error
- [ ] Identify failing component
- [ ] Check props being passed
- [ ] Check for null/undefined access
- [ ] Verify imports

#### For State Issues:
- [ ] Check React DevTools
- [ ] Trace state changes
- [ ] Verify useState/useEffect
- [ ] Check for stale closures
- [ ] Verify context values

#### For API Issues:
- [ ] Check Network tab
- [ ] Verify endpoint URL
- [ ] Check request payload
- [ ] Handle loading state
- [ ] Handle error state

#### For Navigation Issues:
- [ ] Check route definitions
- [ ] Verify navigation calls
- [ ] Check for guards/redirects
- [ ] Verify URL params

### Step 4: Implement Fix
```
Fix Applied: [description]
Files Changed: [list]
Testing: [how to verify]
```

### Step 5: Verify Fix
- [ ] No console errors
- [ ] Flow works end-to-end
- [ ] No visual regressions
- [ ] Works in target browsers

---

## Outputs

### Primary Deliverable: Fixed Code + Report
```markdown
# Frontend Fix Report - [Issue ID]

## Problem
[Description of what was broken]

## Root Cause
[Why it was broken]

## Solution
[What was changed]

## Files Modified
| File | Change |
|------|--------|
| Step4WorkerInfo.jsx | Fixed null check |
| api.js | Added error handling |

## Code Changes
```diff
- old code
+ new code
```

## Testing
- [ ] Manual test: [steps]
- [ ] No console errors
- [ ] Flow works end-to-end

## Screenshots
[Before/After if applicable]
```

### Secondary Deliverables
- [ ] Updated component tests
- [ ] Documentation updates
- [ ] Related issues found

---

## Common Frontend Fixes

### React/JSX

```jsx
// Fix: Null check before render
// Before (crashes if data is null)
return <div>{data.name}</div>

// After (safe render)
return <div>{data?.name ?? 'Loading...'}</div>
```

```jsx
// Fix: Proper loading/error states
const [data, setData] = useState(null);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);

useEffect(() => {
  fetchData()
    .then(setData)
    .catch(setError)
    .finally(() => setLoading(false));
}, []);

if (loading) return <Loading />;
if (error) return <Error message={error.message} />;
if (!data) return <Empty />;
return <Content data={data} />;
```

```jsx
// Fix: Form submission with validation
const handleSubmit = async (e) => {
  e.preventDefault();
  
  // Validate
  const errors = validate(formData);
  if (Object.keys(errors).length > 0) {
    setErrors(errors);
    return;
  }
  
  // Submit
  setSubmitting(true);
  try {
    await api.submit(formData);
    navigate('/success');
  } catch (err) {
    setError(err.message);
  } finally {
    setSubmitting(false);
  }
};
```

```jsx
// Fix: Navigation with state
// Bad
window.location.href = '/next';

// Good
navigate('/next', { state: { data } });
```

---

## Step Components Specific Fixes

For the Step1-8 flow in this project:

```jsx
// Fix: Step navigation validation
const canProceed = () => {
  // Validate current step data
  const stepData = getStepData(currentStep);
  const errors = validateStep(currentStep, stepData);
  return Object.keys(errors).length === 0;
};

const handleNext = () => {
  if (canProceed()) {
    setCurrentStep(currentStep + 1);
  } else {
    setShowErrors(true);
  }
};
```

```jsx
// Fix: Preserve data between steps
// Use context or state management
const [eventData, setEventData] = useState({
  step1: {},
  step2: {},
  // ...
});

const updateStepData = (step, data) => {
  setEventData(prev => ({
    ...prev,
    [step]: { ...prev[step], ...data }
  }));
};
```

---

## Checklist Before Submitting Fix

- [ ] No console errors or warnings
- [ ] Loading states handled
- [ ] Error states handled
- [ ] Form validation works
- [ ] Navigation works correctly
- [ ] Data persists between steps
- [ ] Responsive (if required)
- [ ] Accessible (keyboard nav, labels)
- [ ] Works in target browsers

---

## Notes
- Always check console first
- Use React DevTools for state debugging
- Test the full flow, not just the fixed component
- Coordinate with `backend-fixer` if API changes needed
- Flag to `ui-consistency-checker` if visual patterns change
