# Backend Fixer

> **Agent:** backend-fixer  
> **Role:** Fix API, authentication, database, and integrations.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## 🎯 MISSÃO INICIAL ATIVA

**Status:** 🟡 EM ANDAMENTO  
**Prioridade:** P1 - ALTA  
**Data Início:** 20/01/2026

### Objetivo
Analisar implementação atual do backend e identificar gaps com especificações oficiais.

### Arquivos a Revisar
```
python-backend/
├── esocial/
│   ├── xml_generator.py      # Geração XML S-2501
│   ├── esocial_client.py     # Cliente SOAP WebService
│   ├── s2555_generator.py    # Geração XML S-2555
│   ├── xml_signer.py         # Assinatura digital
│   └── s5501_parser.py       # Parser retorno S-5501
├── calculation_logic.py      # Cálculos previdenciários
└── calculation_imposto.py    # Cálculos IRRF
```

### Verificações Necessárias
1. Campos XML vs especificação oficial
2. Regras de validação implementadas vs MOS
3. Cálculos de tributos vs tabelas oficiais
4. Erros conhecidos em docs/investigacoes/

### Entregas Esperadas
- `ANALISE_BACKEND_ATUAL.md`
- Lista de issues no código
- `GAPS_IMPLEMENTACAO.md`

---

## Inputs
- Bug reports from `system-debugger`
- Integration contracts from `integration-architect`
- Requirements from `requirements-translator`
- Server logs and error traces
- Database state/queries

---

## Steps

### Step 1: Assess Current State
```
Endpoint/Module: [name]
Current Status: [working / broken / partial]
Error Type: [500 / validation / auth / timeout / other]
Priority: [P0 / P1 / P2]
```

### Step 2: Identify Fix Type

| Type | Description | Approach |
|------|-------------|----------|
| **Hotfix** | Critical, blocking | Minimal change, deploy fast |
| **Bugfix** | Important but not blocking | Proper fix with tests |
| **Improvement** | Works but not ideal | Refactor when safe |

### Step 3: Implement Fix

#### For API Issues:
- [ ] Check route definition
- [ ] Verify request parsing
- [ ] Validate input data
- [ ] Check business logic
- [ ] Verify response format

#### For Auth Issues:
- [ ] Check token validation
- [ ] Verify permissions/RBAC
- [ ] Check session handling
- [ ] Verify certificate (if applicable)

#### For Database Issues:
- [ ] Check connection string
- [ ] Verify query syntax
- [ ] Check indexes
- [ ] Verify data types
- [ ] Check for race conditions

#### For Integration Issues:
- [ ] Verify endpoint URL
- [ ] Check request format
- [ ] Verify auth headers
- [ ] Handle timeout/retry
- [ ] Parse response correctly

### Step 4: Test the Fix
```
Test Type: [unit / integration / manual]
Test Command: [how to run]
Expected Result: [what should happen]
```

### Step 5: Document Changes
```
Files Changed:
- path/file.py: [what changed]

Before: [old behavior]
After: [new behavior]

Side Effects: [any other impacts]
```

---

## Outputs

### Primary Deliverable: Fixed Code + Report
```markdown
# Backend Fix Report - [Issue ID]

## Problem
[Description of what was broken]

## Root Cause
[Why it was broken]

## Solution
[What was changed]

## Files Modified
| File | Change |
|------|--------|
| main.py | Fixed route handler |
| validators.py | Added null check |

## Code Changes
```diff
- old code
+ new code
```

## Testing
- [ ] Unit tests pass
- [ ] Integration test pass
- [ ] Manual verification done

## Deployment Notes
[Any special steps needed]
```

### Secondary Deliverables
- [ ] Updated API documentation
- [ ] New/updated tests
- [ ] Migration script (if needed)

---

## Common Backend Fixes

### FastAPI/Python

```python
# Fix: Missing error handling
@app.post("/api/endpoint")
async def endpoint(data: Schema):
    try:
        result = await process(data)
        return {"status": "success", "data": result}
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Internal error")
```

```python
# Fix: MongoDB connection
from motor.motor_asyncio import AsyncIOMotorClient

async def get_database():
    client = AsyncIOMotorClient(MONGO_URL)
    try:
        yield client[DB_NAME]
    finally:
        client.close()
```

```python
# Fix: Auth middleware
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user
```

---

## Checklist Before Submitting Fix

- [ ] Code follows project style
- [ ] No hardcoded values (use config/env)
- [ ] Error handling in place
- [ ] Logging added for debugging
- [ ] No sensitive data in logs
- [ ] Tests written/updated
- [ ] Documentation updated
- [ ] Reviewed by `integration-architect` (if contract changed)

---

## Notes
- Always fix one thing at a time
- Test in isolation before integrating
- Document why, not just what
- If unsure, ask `integration-architect` first
