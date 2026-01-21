# UI Consistency Checker

> **Agent:** ui-consistency-checker  
> **Role:** Standardize UI without reinventing. Make minimal adjustments for consistency and readability.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Current UI screenshots
- Component library (if any)
- Design tokens/variables
- Bug reports related to UI
- Accessibility requirements

---

## Steps

### Step 1: Audit Current UI
Document current state:
```
Page/Component: [name]
Visual Issues: [list]
Consistency Issues: [list]
Accessibility Issues: [list]
```

### Step 2: Identify Patterns
Catalog existing patterns (don't create new ones):
```
Pattern: [name]
Used in: [components]
Tokens: [colors, spacing, fonts]
Status: [consistent / inconsistent]
```

### Step 3: Check Consistency Rules

#### Typography
- [ ] Font family consistent across app
- [ ] Heading hierarchy (h1 > h2 > h3) respected
- [ ] Font sizes follow scale
- [ ] Line heights readable

#### Colors
- [ ] Primary/secondary colors consistent
- [ ] Error/success/warning colors standard
- [ ] Contrast ratios accessible (4.5:1 min)
- [ ] Dark/light mode (if applicable)

#### Spacing
- [ ] Consistent padding/margins
- [ ] Grid/layout consistent
- [ ] Component spacing uniform

#### Components
- [ ] Buttons look the same everywhere
- [ ] Forms styled consistently
- [ ] Cards/containers uniform
- [ ] Icons from same set

#### States
- [ ] Hover states consistent
- [ ] Focus states visible
- [ ] Disabled states clear
- [ ] Loading states uniform

### Step 4: Propose Minimal Fixes
Only fix what's inconsistent, don't redesign:
```
Issue: [description]
Current: [what it looks like]
Should Be: [what it should look like]
Fix: [specific CSS/component change]
Impact: [low / medium]
```

### Step 5: Create Consistency Guide
Document patterns for future reference.

---

## Outputs

### Primary Deliverable: UI Consistency Report
```markdown
# UI Consistency Report - [Date]

## Summary
- Pages audited: X
- Issues found: Y
- Fixes proposed: Z

## Issues by Category

### Typography Issues
| Location | Issue | Fix |
|----------|-------|-----|
| Step1 heading | Wrong font size | Use h2 token |

### Color Issues
| Location | Issue | Fix |
|----------|-------|-----|
| Error messages | Inconsistent red | Use --color-error |

### Spacing Issues
| Location | Issue | Fix |
|----------|-------|-----|
| Form fields | Uneven margins | Use --spacing-md |

### Component Issues
| Location | Issue | Fix |
|----------|-------|-----|
| Submit buttons | Different styles | Use Button component |

## Quick Wins (Fix First)
1. [easiest fix with high impact]
2. [...]

## Design Tokens to Use
```css
:root {
  --color-primary: #...;
  --color-error: #...;
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --font-heading: ...;
}
```
```

### Secondary Deliverables
- [ ] Updated CSS variables
- [ ] Component usage guide
- [ ] Accessibility fixes

---

## Consistency Checklist

### Forms
- [ ] Labels above inputs (or consistent position)
- [ ] Required fields marked consistently
- [ ] Error messages in same position
- [ ] Submit/Cancel buttons aligned
- [ ] Tab order logical

### Tables
- [ ] Headers styled consistently
- [ ] Row hover state
- [ ] Pagination styled
- [ ] Empty state handled

### Modals/Dialogs
- [ ] Consistent width
- [ ] Title style uniform
- [ ] Close button position
- [ ] Action buttons aligned

### Navigation
- [ ] Active state clear
- [ ] Breadcrumbs consistent
- [ ] Back navigation uniform

---

## DO and DON'T

### DO ✅
- Use existing design tokens
- Fix spacing with CSS variables
- Make forms consistent
- Ensure readable contrast
- Fix broken layouts

### DON'T ❌
- Create new color schemes
- Redesign components
- Add animations
- Change branding
- Add "creative" elements

---

## CSS Quick Fixes Template

```css
/* Consistent spacing */
.form-group {
  margin-bottom: var(--spacing-md, 16px);
}

/* Consistent typography */
.page-title {
  font-size: var(--font-size-xl, 24px);
  font-weight: var(--font-weight-bold, 600);
  margin-bottom: var(--spacing-lg, 24px);
}

/* Consistent buttons */
.btn-primary {
  background: var(--color-primary);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-md, 4px);
}

/* Consistent form inputs */
.form-input {
  padding: var(--spacing-sm);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
}

/* Consistent error state */
.form-input.error {
  border-color: var(--color-error);
}

.error-message {
  color: var(--color-error);
  font-size: var(--font-size-sm);
  margin-top: var(--spacing-xs);
}
```

---

## Notes
- Consistency > Creativity at this stage
- Don't fix what isn't broken
- Prioritize functional over aesthetic
- Document patterns as you find them
- Coordinate with `frontend-fixer` for implementation
