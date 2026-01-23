# Test Writer

> **Agent:** test-writer  
> **Role:** Create essential tests covering critical flows.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## 🎯 MISSÃO INICIAL ATIVA

**Status:** ⬜ AGUARDANDO (depende do requirements-translator)  
**Prioridade:** P1 - ALTA  
**Data Início:** 20/01/2026

### Objetivo
Criar plano de testes completo para eventos S-2500 e S-2501 baseado nas videoaulas oficiais.

### Fonte de Cenários
Videoaulas: https://www.gov.br/esocial/pt-br/empresas/videoaulas-processos-trabalhistas

### Cenários Obrigatórios (por tpContr)

| tpContr | Cenário | Aula Referência |
|---------|---------|----------------|
| 1 | Vínculo formalizado, sem alteração | Aula 2.2 |
| 2 | Alteração na data de admissão | Aula 2.3 |
| 3 | Inclusão/alteração data desligamento | Aula 2.4 |
| 4 | Alteração admissão e desligamento | Aula 2.5 |
| 5 | Reconhecimento de vínculo | Aula 2.6 |
| 6 | TSVE sem reconhecimento | Aula 2.7 |
| 7 | Vínculo anterior ao eSocial | Aula 2.8 |
| 8 | Responsabilidade indireta | Aula 2.9 |
| 9 | Unificação contratual | Aula 2.10 |

### Entregas Esperadas
- `PLANO_TESTES_S2500_S2501.md`
- `test_cases_s2501.json`
- `DADOS_TESTE_POR_TPCONTR.md`

---

## Inputs
- Requirements from `requirements-translator`
- Critical flows from `integration-architect`
- Bug fixes from `backend-fixer` / `frontend-fixer`
- Existing test coverage

---

## Steps

### Step 1: Identify Critical Flows
List the flows that MUST work:
```
Priority 1 (Must Test):
- [ ] Authentication flow
- [ ] Core business flow (Steps 1-8)
- [ ] Data persistence
- [ ] XML generation
- [ ] External integrations

Priority 2 (Should Test):
- [ ] Error handling
- [ ] Edge cases
- [ ] Validation rules
```

### Step 2: Map Test Types Needed

| Flow | Unit Test | Integration Test | E2E Test |
|------|-----------|------------------|----------|
| Login | ✅ | ✅ | ✅ |
| Validation | ✅ | - | - |
| API Endpoints | ✅ | ✅ | - |
| Full Flow | - | - | ✅ |
| XML Generation | ✅ | ✅ | - |

### Step 3: Write Test Cases
For each test:
```
Test ID: TC-[number]
Type: [unit / integration / e2e]
Flow: [which flow it tests]
Description: [what it verifies]
Preconditions: [setup required]
Steps: [test steps]
Expected Result: [what should happen]
```

### Step 4: Implement Tests
Write actual test code following project conventions.

### Step 5: Verify Coverage
- [ ] Critical flows have tests
- [ ] Bug fixes have regression tests
- [ ] Tests pass consistently

---

## Outputs

### Primary Deliverable: Test Suite
```markdown
# Test Suite - [Feature/Module]

## Test Coverage
- Critical Flows: X/Y covered
- Unit Tests: Z tests
- Integration Tests: W tests
- E2E Tests: V tests

## Test Cases

### TC-001: User Login Success
- **Type:** Integration
- **Flow:** Authentication
- **Description:** Verify user can log in with valid credentials
- **Preconditions:** User exists in database
- **Steps:**
  1. POST /api/login with valid credentials
  2. Receive token in response
- **Expected:** 200 OK, token returned

### TC-002: User Login Invalid Password
...
```

### Secondary Deliverables
- [ ] Test files created
- [ ] CI/CD integration (if needed)
- [ ] Coverage report

---

## Test Templates

### Python (pytest) - Unit Test
```python
import pytest
from validators import validate_cpf

class TestCPFValidation:
    """Test CPF validation rules"""
    
    def test_valid_cpf(self):
        """TC-001: Valid CPF should pass validation"""
        assert validate_cpf("12345678909") == True
    
    def test_invalid_cpf_wrong_length(self):
        """TC-002: CPF with wrong length should fail"""
        assert validate_cpf("123") == False
    
    def test_invalid_cpf_all_same_digits(self):
        """TC-003: CPF with all same digits should fail"""
        assert validate_cpf("11111111111") == False
    
    def test_empty_cpf(self):
        """TC-004: Empty CPF should fail"""
        assert validate_cpf("") == False
        assert validate_cpf(None) == False
```

### Python (pytest) - Integration Test
```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

class TestAuthEndpoints:
    """Integration tests for authentication"""
    
    def test_login_success(self, test_user):
        """TC-010: Login with valid credentials"""
        response = client.post("/api/login", json={
            "username": test_user.username,
            "password": "valid_password"
        })
        assert response.status_code == 200
        assert "token" in response.json()
    
    def test_login_invalid_password(self, test_user):
        """TC-011: Login with invalid password"""
        response = client.post("/api/login", json={
            "username": test_user.username,
            "password": "wrong_password"
        })
        assert response.status_code == 401
        assert "error" in response.json()
```

### JavaScript (Jest) - Unit Test
```javascript
import { validateCPF, formatCPF } from '../utils/validators';

describe('CPF Validation', () => {
  test('TC-001: valid CPF should pass', () => {
    expect(validateCPF('12345678909')).toBe(true);
  });

  test('TC-002: invalid CPF should fail', () => {
    expect(validateCPF('11111111111')).toBe(false);
  });

  test('TC-003: formatted CPF should be valid', () => {
    expect(validateCPF('123.456.789-09')).toBe(true);
  });
});
```

### Playwright - E2E Test
```javascript
import { test, expect } from '@playwright/test';

test.describe('Authentication Flow', () => {
  test('TC-020: complete login flow', async ({ page }) => {
    // Go to login page
    await page.goto('/login');
    
    // Fill credentials
    await page.fill('[name="username"]', 'testuser');
    await page.fill('[name="password"]', 'testpass');
    
    // Submit
    await page.click('button[type="submit"]');
    
    // Verify redirect to dashboard
    await expect(page).toHaveURL('/dashboard');
    await expect(page.locator('h1')).toContainText('Dashboard');
  });
  
  test('TC-021: show error for invalid login', async ({ page }) => {
    await page.goto('/login');
    await page.fill('[name="username"]', 'invalid');
    await page.fill('[name="password"]', 'wrong');
    await page.click('button[type="submit"]');
    
    await expect(page.locator('.error-message')).toBeVisible();
  });
});
```

---

## Test Naming Convention

```
test_<what>_<condition>_<expected>

Examples:
test_login_valid_credentials_returns_token
test_cpf_all_same_digits_returns_invalid
test_xml_missing_required_field_throws_error
```

---

## Minimum Test Coverage

For this project, minimum tests needed:

### Backend (Python)
- [ ] Validators: CPF, CNPJ, dates
- [ ] XML generation: structure, required fields
- [ ] API endpoints: auth, CRUD operations
- [ ] Database: connection, queries

### Frontend (React)
- [ ] Form validation
- [ ] API calls (mocked)
- [ ] Navigation flow

### E2E (Playwright)
- [ ] Full login flow
- [ ] Complete Steps 1-8 flow
- [ ] Error handling displays

---

## Test Fixtures

```python
# conftest.py
import pytest
from database import get_test_db

@pytest.fixture
def test_db():
    """Provide clean test database"""
    db = get_test_db()
    yield db
    db.cleanup()

@pytest.fixture
def test_user(test_db):
    """Create test user"""
    user = create_user(test_db, {
        "username": "testuser",
        "password": "testpass"
    })
    yield user
    delete_user(test_db, user.id)

@pytest.fixture
def auth_client(test_user):
    """Provide authenticated test client"""
    client = TestClient(app)
    token = login(test_user)
    client.headers["Authorization"] = f"Bearer {token}"
    return client
```

---

## Notes
- Test critical paths first
- One assertion per test when possible
- Use descriptive test names
- Clean up test data
- Tests should be independent
- Mock external services
