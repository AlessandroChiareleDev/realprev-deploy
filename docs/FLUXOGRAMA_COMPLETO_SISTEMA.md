# Fluxograma Completo - Sistema eSocial S-2500/S-2501

**Versão:** 1.0  
**Data:** 31/01/2026  
**Sistema:** Gestão de Processos Trabalhistas e Tributos

---

## 📋 Visão Geral do Sistema

O Sistema eSocial S-2500/S-2501 é uma solução completa para processamento de eventos trabalhistas, composto por:

- **Frontend:** React 18 + Vite + Material-UI
- **Backend:** FastAPI + Python 3.13
- **Bancos:** MongoDB (S-2500) + SQLite (S-2501)
- **Testes:** Playwright E2E

---

## 🔄 Fluxo Principal - S-2500 (Processo Trabalhista)

### Wizard de 8 Steps

**Step 1: Event Info**
- `indRetif`: 1=Original, 2=Retificação
- `tpAmb`: 1=Produção, 2=Homologação  
- `procEmi`: 1=App Empregador, 2=Gov, 3=Certificadora, 4=WebService
- `verProc`: Versão da aplicação (1-20 caracteres)

**Step 2: Employer Info**
- `tpInsc`: 1=CNPJ, 2=CPF
- `nrInsc`: 14 dígitos (CNPJ) ou 11 dígitos (CPF)

**Step 3: Process Info**
- `origem`: 1=Varas, 2=TRT, 3=TST, 4=STF
- `nrProcTrab`: 20 dígitos (NNNNNNN-DD.AAAA.J.TT.OOOO)
- `codVara`: 4 dígitos (obrigatório se origem=1)
- `tpTrib`: 1=IRRF, 2=ContribPrev, 3=Ambos
- `dtSentenca`: Data da decisão

**Step 4: Worker Info**
- `cpfTrab`: 11 dígitos (validação CPF)
- `nmTrab`: Nome completo (2-100 caracteres)
- `dtNascto`: Data nascimento (idade mínima 16 anos)

**Step 5: Contract Info** ⭐ (MAIS COMPLEXO)
- `tpContr`: 1=Indeterminado, 2=Determinado, 3=Temporário
- `indContr`: S=Sim, N=Não
- `matricula`: 1-30 caracteres (se indContr=S)
- `codCateg`: 101-799 (30+ categorias)
- `dtAdm`: Data admissão (se indContr=S)
- `tpRegTrab`: 1=CLT, 2=Estatutário
- `natAtividade`: 1=Urbano, 2=Rural
- `dtBase`: Mês referência (AAAA-MM)
- `dtTerm`: Data término (se tpContr=2)

**Step 6: Review & Validation**
- Revisão de todos os dados inseridos
- Validações de campos obrigatórios
- Verificação de formatos (CPF, CNPJ, datas)
- Validação de regras de negócio

**Step 7: Final Confirmation**
- Confirmação final dos dados
- Opção de editar qualquer step

**Step 8: XML Generation**
- Geração do XML eSocial
- Validação contra XSD S-2500
- Assinatura digital (opcional)
- Envio para backend
- Transmissão ao eSocial Gov
- Recebimento de protocolo

---

## 📊 Estrutura de Dados - MongoDB

### Collection: esocial_events
```javascript
{
  _id: ObjectId,
  eventType: "S-2500",
  status: "pending|sent|error|success",
  eventInfo: {
    indRetif: 1,
    tpAmb: 2,
    procEmi: 1,
    verProc: "1.0"
  },
  employerInfo: {
    tpInsc: 1,
    nrInsc: "12345678000190"
  },
  processInfo: {
    origem: 1,
    nrProcTrab: "0001234-56.2025.5.01.0001",
    tpTrib: 3,
    dtSentenca: "2025-12-15"
  },
  workerInfo: {
    cpfTrab: "12345678901",
    nmTrab: "João Silva",
    dtNascto: "1980-01-15"
  },
  contractInfo: {
    tpContr: 1,
    indContr: "S",
    codCateg: 101
  },
  xmlContent: "<eSocial>...</eSocial>",
  protocol: "1.2.202501290001234567",
  createdAt: ISODate("2026-01-31T10:00:00Z"),
  updatedAt: ISODate("2026-01-31T10:00:00Z")
}
```

---

## 🔐 Fluxo de Validação

### Sequência de Validação

1. **Frontend (Client-side)**
   - Validação imediata de campos
   - Máscaras de entrada (CPF, CNPJ, datas)
   - Feedback visual instantâneo

2. **Backend (Server-side)**
   - Validação de regras de negócio
   - Verificação de dados no banco
   - Validação contra XSD

3. **eSocial Gov**
   - Validação final do XML
   - Processamento do evento
   - Retorno de protocolo ou erros

---

## 📈 Status do Evento

### Ciclo de Vida

- **draft**: Rascunho em criação
- **validating**: Em validação
- **valid**: Validação OK
- **generating**: Gerando XML
- **pending**: XML gerado, aguardando envio
- **sending**: Enviando ao eSocial
- **sent**: Enviado, aguardando protocolo
- **processed**: Processado com sucesso
- **error**: Erro no processamento
- **rejected**: Rejeitado pelo eSocial

---

## 🎨 Componentes Frontend

### Estrutura React

```
App.jsx
├── Router
│   ├── LoginPage
│   ├── DashboardPage
│   └── S2500Page
│       └── WizardContainer
│           ├── Step1EventInfo
│           ├── Step2EmployerInfo
│           ├── Step3ProcessInfo
│           ├── Step4WorkerInfo
│           ├── Step5ContractInfo
│           ├── Step6Review
│           ├── Step7Confirmation
│           └── Step8XMLGeneration
└── Shared Components
    ├── TextField (MUI)
    ├── Select (MUI)
    ├── Button (MUI)
    └── Stepper (MUI)
```

---

## 🔧 API Endpoints

### Backend FastAPI

**Autenticação:**
- `POST /auth/login` - Login de usuário
- `POST /auth/logout` - Logout

**Eventos S-2500:**
- `POST /events/s2500` - Criar evento
- `GET /events` - Listar eventos
- `GET /events/:id` - Buscar evento
- `PUT /events/:id` - Atualizar evento
- `DELETE /events/:id` - Deletar evento

**Validações:**
- `POST /validate/cpf` - Validar CPF
- `POST /validate/cnpj` - Validar CNPJ
- `POST /validate/date` - Validar data
- `POST /validate/process-number` - Validar número processo

**eSocial:**
- `POST /esocial/send/:id` - Enviar ao eSocial
- `GET /esocial/status/:id` - Consultar status

---

## 📋 Tabela de Validações

### Step 1 - Event Info
| Campo | Tipo | Obrigatório | Validação | Valores |
|-------|------|-------------|-----------|---------|
| indRetif | Select | Sim | - | 1, 2 |
| nrRecibo | Text | Condicional | 23 dígitos | Se indRetif=2 |
| tpAmb | Radio | Sim | - | 1, 2 |
| procEmi | Select | Sim | - | 1-4 |
| verProc | Text | Sim | 1-20 chars | String |

### Step 2 - Employer Info
| Campo | Tipo | Obrigatório | Validação | Valores |
|-------|------|-------------|-----------|---------|
| tpInsc | Radio | Sim | - | 1, 2 |
| nrInsc | Text | Sim | CPF/CNPJ | 11 ou 14 dígitos |

### Step 3 - Process Info
| Campo | Tipo | Obrigatório | Validação | Valores |
|-------|------|-------------|-----------|---------|
| origem | Select | Sim | - | 1-4 |
| nrProcTrab | Text | Sim | Formato | 20 dígitos |
| codVara | Text | Condicional | 4 dígitos | Se origem=1 |
| tpTrib | Select | Sim | - | 1-3 |
| dtSentenca | Date | Sim | <= hoje | AAAA-MM-DD |

### Step 4 - Worker Info
| Campo | Tipo | Obrigatório | Validação | Valores |
|-------|------|-------------|-----------|---------|
| cpfTrab | Text | Sim | Algoritmo CPF | 11 dígitos |
| nmTrab | Text | Sim | 2-100 chars | String |
| dtNascto | Date | Sim | Idade >= 16 | AAAA-MM-DD |

### Step 5 - Contract Info
| Campo | Tipo | Obrigatório | Validação | Valores |
|-------|------|-------------|-----------|---------|
| tpContr | Select | Sim | - | 1-3 |
| indContr | Radio | Sim | - | S, N |
| matricula | Text | Condicional | 1-30 chars | Se indContr=S |
| codCateg | Select | Condicional | - | 101-799 |
| dtAdm | Date | Condicional | <= hoje | Se indContr=S |
| tpRegTrab | Select | Condicional | - | 1, 2 |
| natAtividade | Select | Condicional | - | 1, 2 |
| dtBase | Month | Sim | AAAA-MM | Mês |
| dtTerm | Date | Condicional | > dtAdm | Se tpContr=2 |

---

## 🧪 Testes E2E

### Casos de Teste Principais

**TC001-TC015:** Step 1 (Event Info)
**TC016-TC025:** Step 2 (Employer Info)  
**TC026-TC045:** Step 3 (Process Info)
**TC046-TC057:** Step 4 (Worker Info)
**TC058-TC092:** Step 5 (Contract Info)
**TC093-TC110:** Integração completa

---

## 📈 Performance Benchmarks

| Operação | Tempo Esperado | SLA |
|----------|----------------|-----|
| Renderização Step | < 100ms | < 200ms |
| Validação campo | < 50ms | < 100ms |
| Submit Step | < 500ms | < 1s |
| Geração XML | < 2s | < 5s |
| Envio eSocial | < 10s | < 30s |

---

## 🔒 Segurança

### Camadas de Segurança

1. **Cliente React:** Validação client-side
2. **TLS 1.3:** Criptografia transporte
3. **JWT Token:** Autenticação
4. **Backend FastAPI:** Sanitização inputs
5. **Validação Schemas:** Pydantic models
6. **MongoDB:** Dados criptografados
7. **Certificado Digital:** Assinatura XML
8. **eSocial Gov:** Validação final

---

## 📚 Referências

- **XSD eSocial S-2500:** `docs/ANALISE_XSD_S2500_COMPLETA.md`
- **Plano de Testes:** `e2e-tests/PROMPT_TESTE_E2E_COMPLETO_S2500.md`
- **Dados de Teste:** `e2e-tests/DADOS_TESTE.md`
- **Documentação Técnica:** `docs/DOCUMENTACAO_TECNICA_ESOCIAL.md`
- **Manual eSocial:** https://www.gov.br/esocial/pt-br/documentacao-tecnica

---

*Fluxograma Sistema eSocial S-2500/S-2501*  
*Gerado automaticamente em 31/01/2026*
