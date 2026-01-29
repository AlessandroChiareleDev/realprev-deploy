# 🎯 MEGA PLANO FINAL 1.0 - INTEGRAÇÃO S-2500 NO S-2501

**Data:** 2025-01-05  
**Sistema Principal:** S-2501 (Projeto)  
**Objetivo:** Trazer todas as funcionalidades do S-2500 para o S-2501  

---

## 📋 ESCOPO COMPLETO

### ✅ O que S-2501 JÁ TEM (não mexer):
- Login/Autenticação JWT (4 roles: admin, operador, consulta, user)
- Motor de cálculo (GILRAT, INSS, contribuições)
- Tabelas CNAE, FPAS, FAE, Gilrat
- MainForm (formulário principal)
- SQLite com todas as tabelas de cálculo
- Sistema de usuários

### 🔨 O que PRECISA IMPLEMENTAR:
1. Cadastro de Empresas (Company)
2. Cadastro de Funcionários (Employee)
3. Integração SERPRO (consulta CNPJ/CPF)
4. MongoDB (cache SERPRO + drafts)
5. Wizard S-2500 (8 Steps)
6. Dashboard atualizado com novos menus

---

# 📊 FASES DO PROJETO

## FASE 1: BACKEND - MODELS E DATABASE
**Estimativa:** 1-2 sessões

### 1.1 Adicionar Models no SQLite
- [x] Company (empresa) ✅ FEITO
- [x] Employee (funcionário) ✅ FEITO
- [x] Relacionamento Employee → Company ✅ FEITO

### 1.2 Configurar MongoDB
- [x] Instalar motor (async MongoDB) ✅ FEITO
- [x] Criar conexão ✅ FEITO
- [x] Collections: `serpro_cache`, `s2500_drafts` ✅ FEITO

### Arquivos a modificar:
```
python-backend/
├── models.py          # Adicionar Company, Employee
├── database.py        # Adicionar MongoDB
├── requirements.txt   # Adicionar motor, pymongo
```

---

## FASE 2: BACKEND - SERPRO SERVICE
**Estimativa:** 1-2 sessões

### 2.1 Copiar e adaptar serpro_service.py
- [x] SerproTokenManager (OAuth2) ✅ FEITO
- [x] SerpoCNPJService (consulta CNPJ) ✅ FEITO
- [x] SerpoCPFService (consulta CPF) ✅ FEITO
- [x] Cache 90 dias no MongoDB ✅ FEITO

### 2.2 Credential Service (simplificado)
- [x] Usar variáveis de ambiente (sem encryption_service) ✅ FEITO
- [x] Fallback funcional ✅ FEITO

### Arquivos a criar:
```
python-backend/
├── services/
│   ├── __init__.py
│   ├── serpro_service.py
│   └── credential_service.py  # Versão simplificada
```

---

## FASE 3: BACKEND - ROTAS API
**Estimativa:** 1-2 sessões

### 3.1 Rotas de Company
- [x] POST /api/companies - Criar empresa ✅ FEITO
- [x] GET /api/companies - Listar empresas ✅ FEITO
- [x] GET /api/companies/{cnpj} - Buscar por CNPJ ✅ FEITO
- [x] PUT /api/companies/{id} - Atualizar ✅ FEITO
- [x] DELETE /api/companies/{id} - Deletar ✅ FEITO
- [x] POST /api/companies/from-serpro/{cnpj} - Criar via SERPRO ✅ FEITO

### 3.2 Rotas de Employee
- [x] POST /api/employees - Criar funcionário ✅ FEITO
- [x] GET /api/employees - Listar funcionários ✅ FEITO
- [x] GET /api/employees/{cpf} - Buscar por CPF ✅ FEITO
- [x] GET /api/employees/company/{company_id} - Por empresa ✅ FEITO
- [x] PUT /api/employees/{id} - Atualizar ✅ FEITO
- [x] DELETE /api/employees/{id} - Deletar ✅ FEITO

### 3.3 Rotas SERPRO
- [x] GET /api/serpro/cnpj/{cnpj} - Consultar CNPJ ✅ FEITO
- [x] GET /api/serpro/cpf/{cpf} - Consultar CPF ✅ FEITO

### 3.4 Schemas Pydantic
- [x] CompanyCreate, CompanyUpdate, Company ✅ FEITO
- [x] EmployeeCreate, EmployeeUpdate, Employee ✅ FEITO
- [x] SerproCNPJResponse, SerpoCPFResponse ✅ FEITO

### Arquivos modificados:
```
python-backend/
├── main.py            ✅ Rotas adicionadas
├── schemas.py         ✅ Schemas adicionados
```

---

## FASE 4: FRONTEND - CADASTROS
**Estimativa:** 2-3 sessões

### 4.1 Tela de Empresas
- [x] Companies.js - Lista + Cadastro/edição integrado ✅ FEITO
- [x] Botão "Buscar SERPRO" que auto-preenche ✅ FEITO
- [x] Campos: CNPJ, Razão Social, CNAE, Endereço, etc. ✅ FEITO
- [x] Criar empresa via SERPRO automático ✅ FEITO

### 4.2 Tela de Funcionários
- [x] Employees.js - Lista + Cadastro/edição integrado ✅ FEITO
- [x] Botão "Buscar SERPRO" que auto-preenche ✅ FEITO
- [x] Campos: CPF, Nome, Data Nasc, Empresa vinculada ✅ FEITO
- [x] Filtro por empresa ✅ FEITO

### 4.3 Atualizar Dashboard
- [x] Menu "Empresas" 🏢 ✅ FEITO
- [x] Menu "Funcionários" 👥 ✅ FEITO
- [x] Rotas no React Router ✅ FEITO

### Arquivos criados/modificados:
```
frontend/src/
├── components/
│   ├── Companies.js        ✅ CRIADO
│   ├── Employees.js        ✅ CRIADO
│   ├── DashboardLayout.js  ✅ MODIFICADO (menu)
├── App.js                  ✅ MODIFICADO (rotas)
```

---

## FASE 5: FRONTEND - WIZARD S-2500
**Estimativa:** 3-5 sessões (MAIOR FASE)

### 5.1 Estrutura do Wizard
- [ ] S2500Wizard/index.jsx - Container principal
- [ ] WizardContext - Estado global
- [ ] Auto-save no MongoDB

### 5.2 Steps do Wizard
- [ ] Step1EventInfo.jsx - Identificação do Evento
- [ ] Step2EmployerInfo.jsx - Identificação do Empregador
- [ ] Step3ProcessInfo.jsx - Informações do Processo
- [ ] Step4WorkerInfo.jsx - Identificação do Trabalhador
- [ ] Step5Board.jsx - Contrato e Bases de Cálculo (COMPLEXO)
- [ ] Step6Review.jsx - Revisão
- [ ] Step7Validation.jsx - Validação XSD
- [ ] Step8Generate.jsx - Geração XML

### 5.3 Lista de Eventos
- [ ] S2500List.js - Lista de drafts/eventos
- [ ] Filtros por status
- [ ] Botão "Novo Evento"
- [ ] Botão "Continuar" para drafts

### Arquivos a criar:
```
frontend/src/
├── components/
│   ├── S2500Wizard/
│   │   ├── index.jsx
│   │   ├── WizardContext.jsx
│   │   ├── steps/
│   │   │   ├── Step1EventInfo.jsx
│   │   │   ├── Step2EmployerInfo.jsx
│   │   │   ├── Step3ProcessInfo.jsx
│   │   │   ├── Step4WorkerInfo.jsx
│   │   │   ├── Step5Board.jsx
│   │   │   ├── Step6Review.jsx
│   │   │   ├── Step7Validation.jsx
│   │   │   └── Step8Generate.jsx
│   ├── S2500List.js
```

---

## FASE 6: INTEGRAÇÃO S-2500 → S-2501
**Estimativa:** 1-2 sessões

### 6.1 Endpoint de Importação
- [ ] POST /api/s2501/import-from-s2500
- [ ] Converte dados S-2500 → S-2501
- [ ] Dispara cálculo automático

### 6.2 Botão "Calcular Tributos"
- [ ] No Step 6 ou 8 do Wizard
- [ ] Envia para o MainForm do S-2501
- [ ] Calcula GILRAT, INSS, etc.

### 6.3 Fluxo Completo
```
Wizard S-2500 → Dados Validados → Motor S-2501 → Resultado
```

---

## FASE 7: TESTES E AJUSTES
**Estimativa:** 1-2 sessões

### 7.1 Testes Backend
- [ ] Testar rotas Company/Employee
- [ ] Testar SERPRO (mock ou trial)
- [ ] Testar importação S-2500→S-2501

### 7.2 Testes Frontend
- [ ] Testar cadastros
- [ ] Testar Wizard completo
- [ ] Testar fluxo end-to-end

### 7.3 Ajustes Finais
- [ ] Correção de bugs
- [ ] Melhorias de UX
- [ ] Performance

---

# 📅 CRONOGRAMA ESTIMADO

| Fase | Descrição | Sessões | Status |
|------|-----------|---------|--------|
| 1 | Models e Database | 1-2 | ⏳ Próximo |
| 2 | SERPRO Service | 1-2 | ⬜ |
| 3 | Rotas API | 1-2 | ⬜ |
| 4 | Frontend Cadastros | 2-3 | ⬜ |
| 5 | Wizard S-2500 | 3-5 | ⬜ |
| 6 | Integração | 1-2 | ⬜ |
| 7 | Testes | 1-2 | ⬜ |
| **TOTAL** | | **10-18** | |

---

# 🚀 COMEÇANDO AGORA: FASE 1

## Tarefa 1.1: Adicionar Models Company e Employee

Vou modificar `python-backend/models.py` para adicionar:
- Class Company
- Class Employee
- Relacionamento entre eles

---

**PLANO CRIADO ✅**
**INICIANDO FASE 1...**
