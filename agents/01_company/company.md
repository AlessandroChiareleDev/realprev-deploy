# Company / System Overview

> **Agent:** company-explainer  
> **Role:** Explain exactly what the system does, should do, what's missing, and the product goal.

---

## ⚠️ REGRA OBRIGATÓRIA
```
🚨 ANTES DE QUALQUER AÇÃO, LEIA TODO ESTE DOCUMENTO!
Leia também: MISSAO_S2500_COMPLETO.md para contexto da missão atual.
```

---

## Inputs
- Codebase files (frontend, backend, configs)
- Existing documentation
- User feedback / error reports
- Government documentation dependencies

## Steps
1. Read the main entry points (main.py, package.json, App.jsx/tsx)
2. Map the core modules and their purpose
3. Identify integrations (APIs, databases, external services)
4. Document what works vs what's broken
5. List compliance/government dependencies
6. Create a high-level integration map

## Outputs
- [ ] Filled company overview (sections below)
- [ ] Clear statement of product purpose
- [ ] List of gaps and priorities

---

## 1) What our company does (1 paragraph)
<!-- Explique o propósito do produto de forma direta, sem termos técnicos desnecessários. -->

Sistema de gestão e envio de eventos eSocial para o governo brasileiro. Permite que empresas gerem, validem e transmitam arquivos XML de eventos trabalhistas (S-2500, S-2501, etc.) de forma automatizada, integrando com os serviços do SERPRO/eSocial.

---

## 2) What the software is (objective description)

| Item | Description |
|------|-------------|
| **What it is** | Aplicação web fullstack para gestão de eventos eSocial |
| **Who uses it** | Departamentos de RH, contadores, empresas que precisam reportar ao governo |
| **Main workflow** | Criar evento → Preencher dados → Validar → Gerar XML → Enviar ao eSocial → Receber resposta |
| **Key screens/modules** | Steps 1-8 (EventInfo, EmployerInfo, ProcessInfo, WorkerInfo, Board, ContractInfo, ReviewValidation, XMLGeneration) |

---

## 3) What the software MUST do (requirements baseline)

- [ ] **Must-have #1:** Autenticação funcional com controle de permissões (RBAC)
- [ ] **Must-have #2:** Geração de XML válido conforme layout eSocial vigente
- [ ] **Must-have #3:** Envio e recebimento de respostas do SERPRO/eSocial
- [ ] **Must-have #4:** Persistência correta no MongoDB
- [ ] **Must-have #5:** Validação de dados conforme regras do governo

---

## 4) What is currently broken / missing (current gaps)

| Gap | Status | Impact |
|-----|--------|--------|
| **Gap #1:** | (descrever) | (alto/médio/baixo) |
| **Gap #2:** | (descrever) | (alto/médio/baixo) |
| **Gap #3:** | (descrever) | (alto/médio/baixo) |

---

## 5) Government/Compliance dependencies

| Dependency | Source | Update Frequency |
|------------|--------|------------------|
| **Layout eSocial** | https://www.gov.br/esocial/pt-br/documentacao-tecnica | Versões periódicas |
| **Schemas XSD** | Portal eSocial | A cada versão do layout |
| **Manual de Orientação** | Portal eSocial | A cada atualização de regras |
| **Tabelas do eSocial** | Portal eSocial | Mensal/conforme legislação |

**What needs to be downloaded/validated:**
- [ ] XSD schemas para validação local
- [ ] Tabelas de códigos (natureza jurídica, CBO, etc.)
- [ ] Certificados digitais A1/A3

---

## 6) Integration map (high level)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │────▶│   Backend   │────▶│  MongoDB    │
│  (React)    │     │  (FastAPI)  │     │             │
└─────────────┘     └──────┬──────┘     └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │   SERPRO    │
                   │  (eSocial)  │
                   └─────────────┘
```

**Data Flow:**
1. `Frontend (Steps 1-8)` → coleta dados do usuário
2. `Backend (FastAPI)` → valida, processa, gera XML
3. `MongoDB` → persiste eventos e respostas
4. `SERPRO/eSocial` → recebe XML, retorna protocolo/erros

---

## 7) Definition of Done (when we can say "it works")

- [ ] Login/sessão estável sem erros de autenticação
- [ ] Fluxo completo Steps 1-8 funciona end-to-end
- [ ] XML gerado passa validação XSD
- [ ] Envio ao eSocial retorna protocolo de sucesso
- [ ] Sem erros críticos nos logs
- [ ] Testes passando para fluxo crítico
- [ ] Dados persistidos corretamente no MongoDB

---

## Notes / Observations
<!-- Adicione observações importantes aqui -->
