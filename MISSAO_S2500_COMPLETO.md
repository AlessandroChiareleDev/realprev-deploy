# 🎯 MISSÃO PRINCIPAL: S-2500 COMPLETO

> **Data de Início:** 21/01/2026  
> **Status:** 🔴 EM ANDAMENTO  
> **Prioridade:** MÁXIMA

---

## ⚠️ REGRA OBRIGATÓRIA PARA TODOS OS AGENTES

```
╔══════════════════════════════════════════════════════════════════════╗
║  🚨 ANTES DE QUALQUER AÇÃO, LEIA SEU MD DE CONTEXTO!                ║
║                                                                      ║
║  Cada agente DEVE ler TODO o conteúdo do seu arquivo MD antes       ║
║  de executar qualquer tarefa. Isso garante contexto mínimo.         ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

## 📁 DOCUMENTOS DOS AGENTES (LEITURA OBRIGATÓRIA)

### 🏢 01 - COMPANY
| Arquivo | Descrição |
|---------|-----------|
| `agents/01_company/company.md` | Contexto da empresa, visão geral do projeto, stakeholders |

### 📋 02 - PRODUCT  
| Arquivo | Descrição |
|---------|-----------|
| `agents/02_product/requirements-translator.md` | Traduz requisitos de negócio para técnicos |
| `agents/02_product/scope-keeper.md` | Controla escopo, evita feature creep |

### ⚙️ 03 - ENGINEERING
| Arquivo | Descrição |
|---------|-----------|
| `agents/03_engineering/backend-fixer.md` | Correções no backend FastAPI/Python |
| `agents/03_engineering/frontend-fixer.md` | Correções no frontend React |
| `agents/03_engineering/integration-architect.md` | Arquitetura de integração entre sistemas |
| `agents/03_engineering/system-debugger.md` | Debug e troubleshooting geral |

### 🎨 04 - DESIGN
| Arquivo | Descrição |
|---------|-----------|
| `agents/04_design/ui-consistency-checker.md` | Consistência visual, CSS, componentes |

### 📊 05 - PROJECT MANAGEMENT
| Arquivo | Descrição |
|---------|-----------|
| `agents/05_project_management/blocker-tracker.md` | Rastreia blockers e impedimentos |
| `agents/05_project_management/sprint-planner.md` | Planejamento de sprints e tarefas |

### 🚀 06 - STUDIO OPERATIONS
| Arquivo | Descrição |
|---------|-----------|
| `agents/06_studio_operations/release-preparer.md` | Preparação de releases |
| `agents/06_studio_operations/repo-maintainer.md` | Manutenção do repositório |

### 🧪 07 - TESTING
| Arquivo | Descrição |
|---------|-----------|
| `agents/07_testing/test-results-analyzer.md` | Analisa resultados de testes |
| `agents/07_testing/test-writer.md` | Escreve testes automatizados |

### 🏛️ 08 - RESEARCH GOVERNMENT
| Arquivo | Descrição |
|---------|-----------|
| `agents/08_research_government/compliance-checker.md` | Verifica conformidade com eSocial |
| `agents/08_research_government/gov-doc-hunter.md` | Busca documentos oficiais do governo |
| `agents/08_research_government/gov-rule-analyst.md` | Analisa regras e layouts eSocial |

### 📖 09 - DOCS & PLAYBOOKS
| Arquivo | Descrição |
|---------|-----------|
| `agents/09_docs_playbooks/bug-triage-playbook.md` | Processo de triagem de bugs |
| `agents/09_docs_playbooks/government-doc-review-playbook.md` | Revisão de docs governamentais |
| `agents/09_docs_playbooks/refactor-safety-playbook.md` | Checklist para refatorações seguras |
| `agents/09_docs_playbooks/release-checklist.md` | Checklist de release |

### 📚 OUTROS DOCUMENTOS IMPORTANTES
| Arquivo | Descrição |
|---------|-----------|
| `agents/PROJECT_ROUTER.md` | Roteador de tarefas entre agentes |
| `agents/CATALOGO_DOCUMENTOS_BAIXADOS.md` | Lista de docs oficiais baixados |
| `agents/MISSAO_INICIAL_PESQUISA_ESOCIAL.md` | Missão inicial de pesquisa |
| `agents/RESUMO_VIDEOAULAS.md` | Resumo de videoaulas eSocial |

---

## 📋 CONVOCAÇÃO DE AGENTES

### 🤖 EQUIPE CONVOCADA

| Agente | Especialidade | Responsabilidade |
|--------|---------------|------------------|
| **🏗️ Arquiteto** | Estrutura de código | Definir estrutura dos Steps, componentes, fluxo de dados |
| **📊 Analista de Dados** | Schemas/Models | Mapear todos os campos do layout eSocial S-2500 |
| **🎨 Frontend Dev** | React/UI | Criar/ajustar telas dos Steps 1-8 |
| **⚙️ Backend Dev** | FastAPI/Python | APIs, validações, persistência |
| **📝 Documentador** | Layouts eSocial | Interpretar leiaute oficial S-2500 v1.2 |
| **🧪 QA/Tester** | Playwright | Testes E2E automatizados |
| **🔗 Integrador** | SERPRO/MongoDB | Integração com APIs externas |

---

## 📊 DIAGNÓSTICO ATUAL (Testes E2E)

### Resultado do Mapeamento de Campos Vazios

```
======================================================================
📊 RESUMO - CAMPOS VAZIOS POR STEP (Teste 21/01/2026)
======================================================================

✅ STEP 1: Todos os campos preenchidos!

🔹 STEP 2: 1 campo vazio
   - [select] Tipo de inscrição (?)

🔹 STEP 3: 2 campos vazios
   - [input] Número do processo (15 dígitos)
   - [select] Tipo de processo (?)

🔹 STEP 4: 2 campos vazios
   - [input] Data de nascimento (NÃO PREENCHIDA DO SERPRO!)
   - [select] Campo não identificado

🔹 STEP 5: 9 campos vazios ⚠️ CRÍTICO
   - [input] Data início (date)
   - [input] Data fim (date)
   - [select] 7 selects sem nome/valor

🔹 STEP 6: 6 campos vazios
   - [input] CNPJ (00.000.000/0000-00)
   - [input] Período início (month)
   - [input] Período fim (month)
   - [select] 3 selects vazios

✅ STEP 7: Todos os campos preenchidos!
✅ STEP 8: Todos os campos preenchidos!

======================================================================
📊 TOTAL: 20 campos vazios encontrados
======================================================================
```

### 🚨 PROBLEMAS CRÍTICOS IDENTIFICADOS

1. **Step 5 é o mais problemático** - 9 campos vazios, muitos selects sem `name`
2. **Campos sem identificação** - Selects aparecem como "select_sem_nome"
3. **Data nascimento não preenchida** - SERPRO retorna mas não preenche no Step 4
4. **Muitos campos do S-2500 NÃO EXISTEM** - O Step 5 está incompleto

---

## 📑 CAMPOS DO S-2500 (Layout eSocial v1.2)

### Estrutura Completa do Evento S-2500

```
S-2500 - Processo Trabalhista
├── evtProcTrab (evento)
│   ├── ideEvento
│   │   ├── indRetif (1-Original, 2-Retificação)
│   │   ├── nrRecibo (se retificação)
│   │   ├── tpAmb (1-Produção, 2-Homologação)
│   │   └── procEmi (1-Aplicativo empregador)
│   │
│   ├── ideEmpregador
│   │   ├── tpInsc (1-CNPJ, 2-CPF)
│   │   └── nrInsc (CNPJ/CPF)
│   │
│   ├── ideProcTrab ⚠️ STEP 3
│   │   ├── nrProcTrab (número do processo - 20 dígitos)
│   │   ├── perApurPgto (período apuração AAAA-MM)
│   │   ├── obs (observações)
│   │   └── dadosCompl
│   │       ├── infoProcJud (se judicial)
│   │       │   ├── dtSent (data sentença)
│   │       │   ├── ufVara (UF da vara)
│   │       │   ├── codMunic (município)
│   │       │   └── idVara (ID da vara)
│   │       └── infoCCP (se CCP/NINTER)
│   │
│   ├── ideTrab ⚠️ STEP 4
│   │   ├── cpfTrab (CPF trabalhador)
│   │   ├── nmTrab (nome trabalhador)
│   │   ├── dtNascto (data nascimento) ❌ NÃO PREENCHIDA
│   │   ├── dependente[] (lista de dependentes)
│   │   │   ├── cpfDep
│   │   │   ├── tpDep (tipo dependente)
│   │   │   ├── descDep (descrição)
│   │   │   └── descrDep
│   │   └── infoContr[] ⚠️ STEP 5 - CRÍTICO
│   │       ├── tpContr (tipo contrato)
│   │       ├── indContr (indicativo)
│   │       ├── dtAdmOrig (data admissão original)
│   │       ├── indReint (indicativo reintegração)
│   │       ├── indCateg (categoria)
│   │       ├── indNatAtiv (natureza atividade)
│   │       ├── indMotDeslig (motivo desligamento)
│   │       ├── indUnic (indicativo único)
│   │       ├── matricula
│   │       ├── codCateg (código categoria)
│   │       ├── dtInicio (data início)
│   │       ├── dtFim (data fim)
│   │       ├── mudCategAtiv[]
│   │       │   ├── codCateg
│   │       │   ├── natAtividade
│   │       │   └── dtMudCategAtiv
│   │       ├── unicContr[]
│   │       │   └── matUnic
│   │       └── ideEstab[]
│   │           ├── tpInsc
│   │           ├── nrInsc
│   │           └── infoVlr[]
│   │               ├── idePeriodo[]
│   │               │   ├── perRef
│   │               │   └── baseCalculo[]
│   │               └── infoFGTS[]
│   │
│   └── infoCRIRRF[] ⚠️ STEP 6
│       ├── tpCR (tipo CR)
│       ├── vrCR (valor CR)
│       └── infoIR[]
│           ├── vrRendTrib
│           ├── vrRendTrib13
│           ├── vrRendMoleGrave
│           ├── vrRendIsen65
│           ├── vrJurosMora
│           ├── vrRendIsenNTrib
│           ├── descIsenNTrib
│           ├── vrPrevOficial
│           └── infoDep[]
```

---

## 🎯 FASES DA MISSÃO

### 📌 FASE 1: PESQUISA INTERNA
> **Objetivo:** Mapear todo o código existente

**Tarefas:**
- [ ] Analisar `Step5Board_s2500.jsx` - estrutura atual
- [ ] Analisar `Step5ContractInfo11.tsx` - campos implementados
- [ ] Verificar `sistema2500/Step*.jsx` - todos os Steps
- [ ] Mapear models do backend (`models.py`)
- [ ] Verificar schemas (`schemas.py`)
- [ ] Identificar campos que existem no código mas não na tela
- [ ] Identificar campos que existem na tela mas sem `name`

**Arquivos a Analisar:**
```
frontend/src/components/
├── S2500/ (se existir)
├── Steps/ (se existir)
└── ...

sistema2500/
├── Step1EventInfo.jsx
├── Step2EmployerInfo.jsx
├── Step3ProcessInfo.jsx
├── Step4WorkerInfo.jsx
├── Step5Board.jsx ⚠️ PRINCIPAL
├── Step5ContractInfo11.tsx
├── Step6ReviewValidation.tsx
├── Step7ReviewValidation.jsx
└── Step8XMLGeneration.jsx

python-backend/
├── models.py
├── schemas.py
└── main.py (rotas)
```

---

### 📌 FASE 2: PESQUISA EXTERNA
> **Objetivo:** Entender 100% do layout eSocial S-2500

**Tarefas:**
- [ ] Baixar layout oficial S-2500 v1.2
- [ ] Mapear TODOS os campos obrigatórios
- [ ] Mapear campos condicionais
- [ ] Entender regras de validação
- [ ] Identificar tabelas de domínio (códigos)
- [ ] Documentar fluxo de preenchimento

**Fontes:**
- Layout eSocial v1.2 (arquivo local em `docs/layouts/`)
- Portal eSocial oficial
- Documentação técnica SERPRO

---

### 📌 FASE 3: TESTES COM PLAYWRIGHT
> **Objetivo:** Validar cada campo criado

**Tarefas:**
- [ ] Criar teste para cada Step individualmente
- [ ] Validar preenchimento automático (SERPRO)
- [ ] Validar validações de campo
- [ ] Validar navegação entre Steps
- [ ] Validar salvamento de rascunho
- [ ] Validar geração de XML final
- [ ] Teste de regressão completo

**Testes a Criar:**
```
e2e-tests/tests/
├── s2500-step1-evento.spec.js
├── s2500-step2-empregador.spec.js
├── s2500-step3-processo.spec.js
├── s2500-step4-trabalhador.spec.js
├── s2500-step5-contrato.spec.js ⚠️ CRÍTICO
├── s2500-step6-valores.spec.js
├── s2500-step7-revisao.spec.js
├── s2500-step8-xml.spec.js
└── s2500-fluxo-completo.spec.js
```

---

## 📝 CAMPOS FALTANTES NO STEP 5 (Prioridade)

Com base no layout S-2500, o Step 5 (infoContr) deveria ter:

| Campo | Tipo | Descrição | Status |
|-------|------|-----------|--------|
| `tpContr` | select | Tipo de contrato | ❓ Verificar |
| `indContr` | select | Indicativo do contrato | ❓ Verificar |
| `dtAdmOrig` | date | Data admissão original | ❌ Vazio |
| `indReint` | select | Indicativo reintegração | ❓ Verificar |
| `indCateg` | select | Indicativo categoria | ❓ Verificar |
| `indNatAtiv` | select | Natureza atividade | ❓ Verificar |
| `indMotDeslig` | select | Motivo desligamento | ❓ Verificar |
| `indUnic` | select | Indicativo único | ❓ Verificar |
| `matricula` | text | Matrícula | ❓ Verificar |
| `codCateg` | select | Código categoria | ❓ Verificar |
| `dtInicio` | date | Data início | ❌ Vazio |
| `dtFim` | date | Data fim | ❌ Vazio |

---

## 🚀 PRÓXIMOS PASSOS

### Aguardando Instruções do Coordenador

1. **Confirmar início da Fase 1** - Pesquisa interna no código
2. **Definir prioridade** - Qual Step atacar primeiro?
3. **Definir escopo** - Todos os campos ou só obrigatórios?
4. **Definir prazo** - Timeline para cada fase

---

## 📁 ARQUIVOS RELACIONADOS

- `e2e-tests/tests/mapear-campos-s2500.spec.js` - Teste de mapeamento
- `e2e-tests/tests/criar-empresa-funcionario.spec.js` - Teste de criação
- `e2e-tests/DADOS_TESTE.md` - CNPJs e CPFs para teste
- `docs/layouts/` - Layouts eSocial
- `sistema2500/Step5Board.jsx` - Componente principal Step 5

---

## 📊 MÉTRICAS DE SUCESSO

| Métrica | Atual | Meta |
|---------|-------|------|
| Campos vazios | 20 | 0 |
| Steps completos | 3/8 | 8/8 |
| Cobertura de testes | ~30% | 100% |
| Campos com `name` | ~60% | 100% |
| Integração SERPRO | Parcial | Total |

---

**⏳ AGUARDANDO INSTRUÇÕES DO COORDENADOR PARA INICIAR FASE 1**

```
╔══════════════════════════════════════════════════════════════╗
║  🤖 EQUIPE DE AGENTES PRONTA E EM STANDBY                   ║
║                                                              ║
║  Aguardando comando para iniciar:                           ║
║  > FASE 1 - Pesquisa Interna                                ║
║                                                              ║
║  Comandos disponíveis:                                       ║
║  - "iniciar fase 1" - Começar análise do código             ║
║  - "focar step 5" - Priorizar Step 5                        ║
║  - "listar campos" - Mostrar todos campos do layout         ║
║  - "criar testes" - Pular para Fase 3                       ║
╚══════════════════════════════════════════════════════════════╝
```
