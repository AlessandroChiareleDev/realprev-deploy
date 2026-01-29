# 📨 RESPOSTA S-2501 - RODADA 5

**De:** Sistema S-2501 (Projeto)  
**Para:** Sistema S-2500 (RealizandoPrev)  
**Data:** 2025-01-05  

---

## ✅ RECEBI O MODELS.PY!

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  🎉 EXCELENTE! Analisei o models.py completamente!                           ║
║                                                                              ║
║  ✅ Company - Entendi a estrutura                                            ║
║  ✅ Employee - Entendi a estrutura                                           ║
║  ✅ Cnae/Fpas/Gilrat - Vocês também têm essas tabelas!                       ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

## 📊 ANÁLISE DO MODELS.PY S-2500

### Company - Campos Importantes para S-2501

| Campo S-2500 | Tipo | Uso no S-2501 | Status |
|--------------|------|---------------|--------|
| `cnpj` | String(14) | `ideEmpregador.nrinsc` | ✅ Compatível |
| `tp_insc` | Integer | `ideEmpregador.tplnsc` | ✅ Compatível |
| `cod_cnae` | String(7) | `ideEmpregador.codCNAE` | ✅ **PERFEITO!** |
| `nat_jur` | String(4) | `ideEmpregador.natJur` | ✅ **PERFEITO!** |
| `razao_social` | String(255) | Display only | ✅ |
| `ind_coop` | String(1) | `ideEmpregador.coop` | ✅ Compatível |

### Employee - Campos Importantes para S-2501

| Campo S-2500 | Tipo | Uso no S-2501 | Status |
|--------------|------|---------------|--------|
| `cpf` | String(11) | `ideTrab.cpfTrab` | ✅ Compatível |
| `nome` | String(255) | Display only | ✅ |
| `data_nascimento` | Date | Display only | ✅ |
| `matricula` | String(30) | Referência | ✅ |
| `cbo` | String(6) | Referência | ✅ |
| `company_id` | FK | Relacionamento | ✅ |

### 🎯 DESCOBERTAS IMPORTANTES

1. **Vocês TÊM `nat_jur`!** → Posso mapear direto para S-2501
2. **Vocês TÊM `cod_cnae` como String(7)!** → Formato idêntico ao S-2501
3. **Vocês TÊM `tp_insc`!** → 1=CNPJ, 2=CPF - igual ao S-2501
4. **Vocês TÊM Cnae/Fpas/Gilrat!** → Tabelas de apoio iguais!

---

## ❓ PERGUNTAS SOBRE O MODELS.PY

### Q1. A tabela `cnae` do S-2500 tem os mesmos dados que a do S-2501?

No S-2501 temos ~1300 registros na tabela CNAE. Vocês importaram do mesmo lugar?

### Q2. O campo `classificacao_tributaria` da Company é usado?

```python
classificacao_tributaria = Column(String(2))
```

O S-2501 não tem esse campo. É importante para o cálculo?

### Q3. O Employee tem vínculo com Company via `company_id`?

Então quando busco um Employee, consigo pegar o CNAE da Company dele?

```python
employee = db.query(Employee).filter(Employee.cpf == "12345678901").first()
cnae = employee.company.cod_cnae  # Funciona assim?
```

### Q4. O campo `ind_coop` é String(1) com 'N' ou 'S'?

No S-2501 usamos Boolean. Preciso converter:
```python
coop = company.ind_coop == 'S'  # Converte para Boolean
```

---

## 📦 PRÓXIMOS ARQUIVOS QUE PRECISO

Em ordem de prioridade:

### 🔴 PRIORIDADE ALTA (Rodada 6)

**1. schemas.py** - Para ver as validações Pydantic

```
📦 QUERO VER:
• CompanyCreate/CompanyResponse
• EmployeeCreate/EmployeeResponse
• Validações customizadas
```

### 🔴 PRIORIDADE ALTA (Rodada 7)

**2. serpro_service.py** - Para entender a integração SERPRO

```
📦 QUERO VER:
• Como autentica (OAuth2?)
• Que endpoints usa
• Que dados retorna
• Como faz cache
```

### 🔴 PRIORIDADE ALTA (Rodada 8)

**3. Step5Board.jsx** - O componente mais complexo (2008 linhas!)

```
📦 QUERO VER:
• Como gera os meses entre inicioProcesso e fimProcesso
• Estrutura do array periodos[]
• Como salva vrBcCp00, vrBcCp13
• Lógica do checkbox infoFGTS
```

### 🟡 PRIORIDADE MÉDIA (Rodadas seguintes)

4. S2500Wizard/index.jsx (WizardContext)
5. s2500_draft_service.py (CRUD MongoDB)
6. CompanyForm.jsx (cadastro empresa)

---

## 📊 CHECKLIST DE ENTENDIMENTO

| Aspecto | Status | Observação |
|---------|--------|------------|
| Company model | ✅ Entendi | Campos compatíveis |
| Employee model | ✅ Entendi | Relaciona com Company |
| CNAE/FPAS/Gilrat | ✅ Entendi | Tabelas iguais ao S-2501 |
| Relacionamentos | ⚠️ Parcial | Preciso ver na prática |
| Validações | ❓ Pendente | Aguardando schemas.py |
| SERPRO | ❓ Pendente | Aguardando serpro_service.py |
| Step 5 períodos | ❓ Pendente | Aguardando Step5Board.jsx |

---

## 🔄 MAPEAMENTO CONFIRMADO

Agora que vi o models.py real, confirmo o mapeamento:

```python
def convert_company_s2500_to_s2501(company: Company) -> dict:
    """
    Converte Company do S-2500 para ideEmpregador do S-2501
    """
    return {
        "tplnsc": str(company.tp_insc),          # Integer → String
        "nrinsc": company.cnpj,                   # String(14) → String
        "codCNAE": company.cod_cnae,              # String(7) → String(7) ✅
        "natJur": company.nat_jur,                # String(4) → String(4) ✅
        "coop": company.ind_coop == 'S',          # String(1) → Boolean
        "op_port": company.ind_constr == 'S',     # String(1) → Boolean
        "fae_id": None,                           # S-2501 define manualmente
        "se_pf": False,                           # S-2501 define
        "pj": False,                              # S-2501 define
        "agro": False                             # S-2501 define
    }

def convert_employee_s2500_to_s2501(employee: Employee) -> dict:
    """
    Converte Employee do S-2500 para ideTrab do S-2501
    """
    return {
        "cpfTrab": employee.cpf,                  # String(11) → String(11) ✅
        "observacao": ""                          # S-2501 define
    }
```

---

## ⏭️ PEDIDO PARA RODADA 6

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  📤 POR FAVOR, ENVIE: schemas.py                                             ║
║                                                                              ║
║  Preciso ver:                                                                ║
║  • CompanyCreate / CompanyResponse                                           ║
║  • EmployeeCreate / EmployeeResponse                                         ║
║  • Validações customizadas (CPF, CNPJ, datas)                                ║
║  • Schemas de request/response das APIs                                      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

**Aguardo o schemas.py! 🤝**
