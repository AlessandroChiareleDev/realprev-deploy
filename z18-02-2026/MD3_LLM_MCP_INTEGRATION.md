# MD3 — Integração LLM/MCP com o Sistema eSocial S-2500/S-2501

> **Gerado em**: Julho 2025  
> **Revisões**: 3x (endpoints API, fluxos XML, capacidades MCP)  
> **Propósito**: Documentar como um modelo LLM via MCP pode operar o sistema de forma autônoma  
> **Cenário**: LLM recebe documentos jurídicos → extrai dados → produz XMLs eSocial → envia ao governo

---

## Sumário

1. [Visão Geral da Integração](#1-visão-geral-da-integração)
2. [Arquitetura LLM + MCP + Sistema](#2-arquitetura-llm--mcp--sistema)
3. [Fluxo Completo: Documento → XML → eSocial](#3-fluxo-completo-documento--xml--esocial)
4. [Endpoints Essenciais para o LLM](#4-endpoints-essenciais-para-o-llm)
5. [Workflow S-2500: Processo Trabalhista via LLM](#5-workflow-s-2500-processo-trabalhista-via-llm)
6. [Workflow S-2501: Tributos via LLM](#6-workflow-s-2501-tributos-via-llm)
7. [Cadeia de Prompts e Extração de Dados](#7-cadeia-de-prompts-e-extração-de-dados)
8. [Formato dos Dados para cada Endpoint](#8-formato-dos-dados-para-cada-endpoint)
9. [Tratamento de Erros e Retificação](#9-tratamento-de-erros-e-retificação)
10. [Repositório WebService e Monitoramento](#10-repositório-webservice-e-monitoramento)
11. [Endpoints de Consulta/Referência](#11-endpoints-de-consultareferência)
12. [Configuração MCP e Ferramentas](#12-configuração-mcp-e-ferramentas)
13. [Checklist de Implementação](#13-checklist-de-implementação)

---

## 1. Visão Geral da Integração

### 1.1 O que o LLM faria

Um modelo LLM integrado via MCP (Model Context Protocol) atuaria como um **agente autônomo** capaz de:

1. **Receber documentos** — Sentenças judiciais, acordos trabalhistas, cálculos de liquidação
2. **Extrair dados estruturados** — CPF, CNPJ, valores, períodos, tipos de contribuição
3. **Validar dados** — Consultar SERPRO (CPF/CNPJ), IBGE (municípios), tabelas de referência
4. **Criar XMLs eSocial** — Montar S-2500 + S-2501 via endpoints da API
5. **Assinar e enviar** — Usar certificado digital já configurado
6. **Monitorar retornos** — Consultar protocolo, baixar S-5501, tratar rejeições

### 1.2 Pré-requisitos

| Requisito | Status |
|-----------|--------|
| Backend FastAPI rodando na porta 8001 | Necessário |
| Certificado digital A1 (.pfx) cadastrado | Necessário |
| Empresa cadastrada (CNPJ) | Necessário |
| Funcionário cadastrado (CPF) | Necessário |
| Token JWT válido | Necessário (via `POST /token`) |

---

## 2. Arquitetura LLM + MCP + Sistema

```
┌──────────────────────────────────────────────────────────┐
│                     MODELO LLM                           │
│  (Claude, GPT, etc. via MCP)                             │
│                                                          │
│  Capacidades:                                            │
│  • Extrair dados de documentos jurídicos                 │
│  • Mapear campos para formato eSocial                    │
│  • Calcular competências e bases                         │
│  • Decidir fluxos (retificação, parcelamento, etc.)      │
└─────────────────┬────────────────────────────────────────┘
                  │ MCP Tools (HTTP calls)
                  ▼
┌──────────────────────────────────────────────────────────┐
│               MCP SERVER / TOOL LAYER                    │
│                                                          │
│  Ferramentas disponíveis:                                │
│  • fetch_webpage (chamadas HTTP à API)                   │
│  • run_in_terminal (cURL direto)                         │
│  • read_file / create_file (leitura de documentos)       │
│  • mcp_filesystem_* (acesso a arquivos)                  │
└─────────────────┬────────────────────────────────────────┘
                  │ HTTP REST API
                  ▼
┌──────────────────────────────────────────────────────────┐
│           FASTAPI BACKEND (porta 8001)                   │
│                                                          │
│  131 endpoints organizados em 25 categorias              │
│  Auth: JWT Bearer Token (OAuth2)                         │
│  DB: SQLite (s2501.db)                                   │
│                                                          │
│  Fluxo principal:                                        │
│  1. Salvar dados → 2. Gerar XML → 3. Assinar →          │
│  4. Enviar → 5. Consultar → 6. Baixar retorno           │
└─────────────────┬────────────────────────────────────────┘
                  │ SOAP + mutual TLS
                  ▼
┌──────────────────────────────────────────────────────────┐
│           eSocial GOV.BR WebService                      │
│  • WsEnviarLoteEventos.svc                               │
│  • WsConsultarLoteEventos.svc                            │
│  Retorno: S-5501 (tributos processados)                  │
└──────────────────────────────────────────────────────────┘
```

---

## 3. Fluxo Completo: Documento → XML → eSocial

### 3.1 Fluxo S-2500 (Processo Trabalhista)

```
DOCUMENTO JURÍDICO (sentença/acordo)
         │
         ▼ LLM extrai dados
┌─────────────────────┐
│ 1. Autenticar       │  POST /token
│ 2. Verificar empresa│  GET /api/companies
│ 3. Verificar trab.  │  GET /api/employees
│ 4. Consultar SERPRO  │  GET /api/serpro/cpf/{cpf}
│ 5. Buscar município │  GET /api/ibge/municipios?uf=SP
│ 6. Salvar draft      │  POST /api/s2500/draft (JSON wizard completo)
│ 7. Gerar XML        │  POST /api/s2500/generate/{draft_id}
│ 8. Assinar XML      │  POST /api/s2500/sign/{draft_id}
│ 9. Enviar ao eSocial│  POST /api/s2500/send/{draft_id}
│ 10. Consultar        │  GET /api/s2500/consultar/{draft_id}
│ 11. Baixar retorno  │  POST /api/s2500/baixar-retorno/{draft_id}
└─────────────────────┘
         │
         ▼
EVENTO PROCESSADO NO eSocial ✅
```

### 3.2 Fluxo S-2501 (Tributos)

```
DADOS DO S-2500 + CÁLCULOS TRIBUTÁRIOS
         │
         ▼ LLM processa dados financeiros
┌─────────────────────┐
│ 1. Autenticar       │  POST /token
│ 2. Criar evento     │  POST /evtcontproc/ (dados completos)
│ 3. Calcular tributos│  POST /calculate/{cpf}
│ 4. Gerar XML        │  POST /api/esocial/s2501/generate
│ 5. Assinar XML      │  POST /api/esocial/assinar/{record_id}
│ 6. Enviar ao eSocial│  POST /api/esocial/enviar/{record_id}
│ 7. Consultar        │  GET /api/esocial/consultar/{record_id}
│ 8. Retorno S-5501   │  POST /api/esocial/s5501/baixar-automatico/{record_id}
└─────────────────────┘
```

---

## 4. Endpoints Essenciais para o LLM

### 4.1 Autenticação (1ª chamada sempre)

```http
POST http://localhost:8001/token
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123
```

**Resposta**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "admin"
}
```

**Todas as chamadas subsequentes**:
```
Authorization: Bearer {access_token}
```

---

### 4.2 S-2500 — Endpoints Completos

#### 4.2.1 Verificar/Criar Empresa

```http
GET http://localhost:8001/api/companies?search=59546515000134
Authorization: Bearer {token}
```

Se não existir:
```http
POST http://localhost:8001/api/companies
Authorization: Bearer {token}
Content-Type: application/json

{
  "tplnsc": 1,
  "nrinsc": "59546515000134",
  "nome": "EMPRESA LTDA",
  "razao_social": "EMPRESA RAZÃO SOCIAL LTDA",
  "codCNAE": "6201501"
}
```

Ou criar a partir do SERPRO:
```http
POST http://localhost:8001/api/companies/from-serpro/59546515000134
Authorization: Bearer {token}
```

#### 4.2.2 Verificar/Criar Funcionário

```http
GET http://localhost:8001/api/employees?search=17453596726&company_id=16
Authorization: Bearer {token}
```

Se não existir:
```http
POST http://localhost:8001/api/employees
Authorization: Bearer {token}
Content-Type: application/json

{
  "cpfTrab": "17453596726",
  "company_id": 16,
  "data_nascimento": "1990-01-01",
  "observacao": "Trabalhador do processo 00001234520245020001"
}
```

#### 4.2.3 Consultar Dados SERPRO (Validação)

```http
GET http://localhost:8001/api/serpro/cpf/17453596726
GET http://localhost:8001/api/serpro/cnpj/59546515000134
GET http://localhost:8001/api/serpro/simples/59546515000134
GET http://localhost:8001/api/serpro/caepf/17453596726
```

#### 4.2.4 Consultar Municípios IBGE

```http
GET http://localhost:8001/api/ibge/municipios?uf=SP&search=Sao%20Paulo
```

**Resposta**: `[{"codigo": "3550308", "nome": "São Paulo", "uf": "SP"}]`

#### 4.2.5 Salvar Draft S-2500 ⭐ (Endpoint Principal)

```http
POST http://localhost:8001/api/s2500/draft
Authorization: Bearer {token}
Content-Type: application/json

{
  "cpf_trab": "17453596726",
  "nm_trab": "ALESSANDRO SILVA",
  "nr_proc_trab": "00001234520245020001",
  "nr_insc": "59546515000134",
  "company_id": "16",
  "employee_id": "9",
  "form_data": {
    "ideEvento": {
      "indRetif": 1,
      "tpAmb": 2,
      "procEmi": 1,
      "verProc": "1.0"
    },
    "ideEmpregador": {
      "tpInsc": 1,
      "nrInsc": "59546515000134"
    },
    "infoProcesso": {
      "origem": 1,
      "nrProcTrab": "00001234520245020001",
      "dadosCompl": {
        "infoProcJud": {
          "dtSent": "2024-01-15",
          "ufVara": "SP",
          "codMunic": "3550308",
          "idVara": "01",
          "tpTrib": 1
        }
      }
    },
    "ideTrab": {
      "cpfTrab": "17453596726",
      "nmTrab": "ALESSANDRO SILVA",
      "dtNascto": "1990-01-01"
    },
    "infoContr": [
      {
        "tpContr": 1,
        "indContr": "S",
        "matricula": "MAT001",
        "codCateg": "101",
        "dtInicio": "2020-01-01",
        "ideEstab": [
          {
            "tpInsc": 1,
            "nrInsc": "59546515000134",
            "infoVlr": {
              "compIni": "2020-01",
              "compFim": "2024-01",
              "indReperc": 1,
              "idePeriodo": [
                {
                  "perRef": "2020-01",
                  "baseCalculo": {
                    "vrBcCpMensal": "1500.00",
                    "vrBcCp13": "0.00"
                  },
                  "infoFGTS": {
                    "vrBcFGTSProcTrab": "1500.00",
                    "vrBcFGTSSefip": "0.00",
                    "vrBcFGTSDecAnt": "0.00"
                  }
                },
                {
                  "perRef": "2020-02",
                  "baseCalculo": {
                    "vrBcCpMensal": "1600.00",
                    "vrBcCp13": "0.00"
                  }
                }
              ]
            }
          }
        ]
      }
    ]
  }
}
```

**Resposta**: `{"id": 3, "message": "Draft salvo com sucesso"}`

#### 4.2.6 Gerar XML

```http
POST http://localhost:8001/api/s2500/generate/3
Authorization: Bearer {token}
```

**Resposta**: `{"success": true, "xml_path": "Repositorio_XML/S2500/S2500_17453596726_..."}`

#### 4.2.7 Assinar XML

```http
POST http://localhost:8001/api/s2500/sign/3
Authorization: Bearer {token}
```

**Resposta**: `{"success": true, "xml_assinado_path": "..._ASSINADO.xml"}`

#### 4.2.8 Enviar ao eSocial

```http
POST http://localhost:8001/api/s2500/send/3
Authorization: Bearer {token}
```

**Resposta**:
```json
{
  "success": true,
  "protocolo": "1.2.2025.1234567890",
  "dh_recepcao": "2025-07-15T10:30:00",
  "cd_resposta": "201",
  "desc_resposta": "Lote recebido com sucesso"
}
```

#### 4.2.9 Consultar Protocolo

```http
GET http://localhost:8001/api/s2500/consultar/3
Authorization: Bearer {token}
```

#### 4.2.10 Baixar Retorno S-5501

```http
POST http://localhost:8001/api/s2500/baixar-retorno/3
Authorization: Bearer {token}
```

---

### 4.3 S-2501 — Endpoints Completos

#### 4.3.1 Criar Evento (Dados Tributários)

```http
POST http://localhost:8001/evtcontproc/
Authorization: Bearer {token}
Content-Type: application/json

{
  "tpInsc": 1,
  "nrInsc": "59546515000134",
  "codCNAE": "6201501",
  "nome": "EMPRESA LTDA",
  "nrProc": "00001234520245020001",
  "tpProc": 1,
  "nrProcTrab": "00001234520245020001",
  "perApurPgto": "2025-01",
  "obs": "Processo trabalhista 1234",
  "perprocini": "2020-01",
  "perprocfim": "2024-01",
  "indRetif": 1,
  "tpAmb": 2,
  "procEmi": 1,
  "verProc": "1.0",
  "cpfTrab": "17453596726",
  "calcTribs": [
    {
      "perRef": "2020-01",
      "vrBcCpMensal": 1500.00,
      "vrBcCp13": 0.00,
      "infoCRContrib": [
        {"tpCR": 108201, "vrCR": 150.00}
      ]
    }
  ],
  "infoCRIRRFs": [
    {
      "tpCR": 593656,
      "vrCR": 500.00,
      "vrCR13": 100.00,
      "infoIR": {
        "vrRendTrib": 5000.00,
        "vrJurosMora": 200.00,
        "vrPrevOficial": 300.00
      },
      "infoRRA": {
        "descRRA": "Rendimentos Recebidos Acumuladamente",
        "qtdMesesRRA": 24,
        "despProcJud": {
          "vlrDespCustas": 500.00,
          "vlrDespAdvogados": 1000.00
        },
        "ideAdv": [
          {"tpInsc": 1, "nrInsc": "12345678000199", "vlrAdv": 1000.00}
        ]
      }
    }
  ],
  "infoIRComplem": {
    "dtLaudo": "2024-06-15",
    "infoDeps": [
      {"cpfDep": "11122233344", "dtNascto": "2010-05-20", "nome": "João", "depIRRF": "S", "tpDep": "03"}
    ]
  }
}
```

#### 4.3.2 Calcular Tributos

```http
POST http://localhost:8001/calculate/17453596726
Authorization: Bearer {token}
Content-Type: application/json

{
  "periodos": [
    {"perRef": "2020-01", "basecal": 1500.00, "basecaldec": 0.00}
  ]
}
```

#### 4.3.3 Gerar XML S-2501

```http
POST http://localhost:8001/api/esocial/s2501/generate
Authorization: Bearer {token}
Content-Type: application/x-www-form-urlencoded

cpf_trab=17453596726&processo=00001234520245020001
```

**Resposta**: `{"success": true, "record_id": 5, "xml_path": "..."}`

#### 4.3.4 Assinar, Enviar, Consultar

```http
POST http://localhost:8001/api/esocial/assinar/5
POST http://localhost:8001/api/esocial/enviar/5
GET  http://localhost:8001/api/esocial/consultar/5
POST http://localhost:8001/api/esocial/s5501/baixar-automatico/5
```

---

### 4.4 Eventos Auxiliares

#### Exclusão de Evento (S-3500)

```http
POST http://localhost:8001/api/esocial/s3500/generate
Authorization: Bearer {token}
Content-Type: application/x-www-form-urlencoded

tp_evento=S-2500&nr_rec_evt=1.2.34567890&nr_proc_trab=00001234520245020001&cpf_trab=17453596726
```

#### Consolidação (S-2555)

```http
POST http://localhost:8001/api/esocial/s2555/generate
Authorization: Bearer {token}
Content-Type: application/x-www-form-urlencoded

cpf_trab=17453596726&processo=00001234520245020001&per_apur_pgto=2025-01&tp_insc=1&nr_insc=59546515000134&tp_amb=2
```

---

## 5. Workflow S-2500: Processo Trabalhista via LLM

### 5.1 Prompt de Extração para o LLM

O LLM receberia uma sentença/acordo trabalhista e deveria extrair:

```
DADOS A EXTRAIR DE UM DOCUMENTO JURÍDICO:

1. EMPREGADOR:
   - CNPJ (14 dígitos)
   - Razão Social
   
2. TRABALHADOR:
   - CPF (11 dígitos)
   - Nome completo
   - Data de nascimento

3. PROCESSO:
   - Número do processo (20 dígitos formato CNJ)
   - Origem (1=Justiça Trabalho, 2=CCP, 3=NINTER)
   - Data da sentença
   - UF da Vara (2 letras)
   - Município (código IBGE 7 dígitos)
   - Vara (identificação)
   - Tipo tributação (1=com cálculo, 2=sem cálculo)

4. CONTRATO:
   - Tipo (1=CLT, 2=Avulso, 3=Diretor, 9=Outros)
   - Se possui vínculo cadastrado (S/N)
   - Matrícula (se houver)
   - Categoria (101=Empregado geral, etc.)
   - Data admissão original

5. VALORES (por competência):
   - Competência inicial (YYYY-MM)
   - Competência final (YYYY-MM)
   - Base INSS mensal por período
   - Base INSS 13° por período
   - Base FGTS por período (opcional)
   - Tipo repercussão (1=com, 2=sem)
```

### 5.2 Decisões que o LLM deve Tomar

| Decisão | Critério |
|---------|----------|
| **tpAmb** | 1=Produção (real), 2=Prod. Restrita (teste) |
| **indRetif** | 1=Original (1ª vez), 2=Retificação (correção) |
| **origem** | Baseado no documento: judicial, CCP ou NINTER |
| **tpContr** | Baseado no tipo de contrato no documento |
| **indContr** | S se trabalhador tem vínculo no eSocial |
| **codCateg** | 101(geral), 102(rural), 701(contrib.individual), etc. |
| **indReperc** | 1=decisão com repercussão tributária INSS/FGTS |
| **tpTrib** | 1=acordo/sentença com cálculo pelo empregador |

---

## 6. Workflow S-2501: Tributos via LLM

### 6.1 Relação S-2500 → S-2501

Após enviar o S-2500, o LLM deve gerar o S-2501 correspondente. A rota frontend já suporta isso:

```
/s2501/company/{companyId}/employee/{employeeId}/from-s2500/{draftId}
```

Mas via API, o LLM segue os endpoints diretamente.

### 6.2 Dados Adicionais do S-2501

Além dos dados do S-2500, o S-2501 requer:

| Dado | Fonte | Endpoint de Consulta |
|------|-------|----------------------|
| Códigos de Receita INSS | Tabela `tabCRPrev` | `GET /tabcrprev/` |
| FPAS → Percentuais | Tabela `fpas` via CNAE | `GET /tabelas/cnae/opcoes/{codcnae}` |
| FAE (Fator Acidentário) | Tabela `fae` | `GET /api/fae/` |
| Tipos Dependente | Tabela `tipo_depen` | `GET /tipodepen/` |
| IRRF Valores | Cálculo manual ou de sentença | — |
| RRA | Dados da sentença | — |
| Despesas Processuais | Documento jurídico | — |
| Advogados | Documento jurídico | — |

### 6.3 Cálculo Automático de Contribuições

O LLM pode usar o endpoint de cálculo para que o sistema compute automaticamente:

```http
POST http://localhost:8001/calculate/17453596726
```

O sistema calcula:
- INSS empregado + empregador
- GILRAT/RAT
- Terceiros (SESI, SENAI, SEBRAE, etc.)
- Alíquotas por período e código CNAE/FPAS

---

## 7. Cadeia de Prompts e Extração de Dados

### 7.1 Prompt Chain Recomendada

```
PROMPT 1 - Extração de Dados do Documento
"Dado o seguinte documento jurídico/trabalhista, extraia os dados no formato JSON
descrito abaixo. Se um campo não estiver presente, use null.
[TEMPLATE JSON - seção 5.1]"

PROMPT 2 - Validação de Dados
"Com os dados extraídos, vou validar:
1. CNPJ é válido? → GET /api/serpro/cnpj/{cnpj}
2. CPF é válido? → GET /api/serpro/cpf/{cpf}
3. Município existe? → GET /api/ibge/municipios?uf={uf}&search={nome}
4. Empresa existe no sistema? → GET /api/companies?search={cnpj}
5. Funcionário existe? → GET /api/employees?search={cpf}"

PROMPT 3 - Montagem do Draft
"Com dados validados, montar o JSON do draft S-2500 seguindo a estrutura
documentada na seção 4.2.5 deste documento."

PROMPT 4 - Execução da Pipeline
"Executar sequencialmente:
1. POST /api/s2500/draft → obter draft_id
2. POST /api/s2500/generate/{draft_id}
3. POST /api/s2500/sign/{draft_id}
4. POST /api/s2500/send/{draft_id}
5. POST /api/s2500/baixar-retorno/{draft_id}
Reportar resultado de cada etapa."
```

### 7.2 Mapeamento Documento → Campo

| No Documento | Campo no Sistema |
|--------------|-----------------|
| "Reclamante: JOÃO DA SILVA" | `nmTrab` |
| "CPF: 123.456.789-00" | `cpfTrab` → "12345678900" (sem pontuação) |
| "Reclamada: EMPRESA X LTDA" | `nome` (empresa) |
| "CNPJ: 12.345.678/0001-90" | `nrInsc` → "12345678000190" |
| "Processo nº 0001234-52.2024.5.02.0001" | `nrProcTrab` → "00012345220245020001" |
| "Sentença proferida em 15/01/2024" | `dtSent` → "2024-01-15" |
| "1ª Vara do Trabalho de São Paulo" | `idVara="01"`, `ufVara="SP"`, `codMunic="3550308"` |
| "Salário mensal: R$ 1.500,00" | `vrBcCpMensal` → "1500.00" |
| "Período: janeiro/2020 a janeiro/2024" | `compIni="2020-01"`, `compFim="2024-01"` |
| "Com repercussão tributária" | `indReperc=1`, `tpTrib=1` |
| "Contrato CLT desde 15/01/2018" | `tpContr=1`, `dtAdmOrig="2018-01-15"` |

---

## 8. Formato dos Dados para cada Endpoint

### 8.1 Auth Token

```
POST /token
Content-Type: application/x-www-form-urlencoded
Body: username=X&password=Y
→ Usar access_token em Header: Authorization: Bearer {token}
```

### 8.2 Companies e Employees

```
POST /api/companies → JSON body {"tplnsc": 1, "nrinsc": "CNPJ14", "nome": "..."}
POST /api/employees → JSON body {"cpfTrab": "CPF11", "company_id": int, ...}
```

### 8.3 S-2500 Draft

```
POST /api/s2500/draft → JSON body completo (ver seção 4.2.5)
→ Resposta: {"id": int}
```

### 8.4 Pipeline Generate → Sign → Send

```
POST /api/s2500/generate/{draft_id} → no body
POST /api/s2500/sign/{draft_id} → no body
POST /api/s2500/send/{draft_id} → no body (ou query ?ambiente=2)
```

### 8.5 S-2501 Evento

```
POST /evtcontproc/ → JSON body extenso (ver seção 4.3.1)
POST /calculate/{cpf} → JSON body com períodos
POST /api/esocial/s2501/generate → form-data (cpf_trab, processo)
POST /api/esocial/assinar/{record_id} → no body
POST /api/esocial/enviar/{record_id} → no body
```

---

## 9. Tratamento de Erros e Retificação

### 9.1 Erros Comuns e Ações

| Erro | Código | Ação do LLM |
|------|--------|-------------|
| Token expirado | 401 | Re-autenticar via `POST /token` |
| Empresa não encontrada | 404 | Criar empresa via `POST /api/companies` |
| Funcionário duplicado | 409 | Atualizar via `PUT /api/employees/{id}` |
| XML rejeitado | `cdResposta=4xx` | Analisar `ocorrencias`, corrigir dados, retificar |
| Draft com status errado | 400 | `POST /api/s2500/reset-status/{id}` para resetar |
| Certificado não encontrado | 404 | Alertar operador humano |

### 9.2 Retificação (quando necessário)

Se o eSocial rejeitar o evento:

```
1. GET /api/s2500/draft/{id} → ler dados e ocorrências
2. Analisar ocorrências (código de erro + descrição)
3. Corrigir dados no JSON
4. POST /api/s2500/draft → salvar com mesmos dados mas corrigidos
   (incluir indRetif=2, nrRecibo do evento original)
5. Re-executar pipeline: generate → sign → send
```

### 9.3 Exclusão de Evento

Se necessário excluir um evento já processado:

```http
POST /api/esocial/s3500/generate
# com tp_evento, nr_rec_evt, nr_proc_trab, cpf_trab
# Depois: assinar → enviar o S-3500
```

---

## 10. Repositório WebService e Monitoramento

### 10.1 Visualizar Envios

```http
GET http://localhost:8001/repos-webservice/
# Lista todos os envios registrados (S-2501)

GET http://localhost:8001/api/s2500/drafts?status=sent
# Lista todos os drafts S-2500 enviados
```

### 10.2 Monitorar Retornos

```http
# Ver retorno S-5501 processado
GET http://localhost:8001/api/esocial/s5501/visualizar/{record_id}

# Download XML retorno
GET http://localhost:8001/api/esocial/s5501/download/{record_id}

# Status dos schedulers de retorno
GET http://localhost:8001/api/esocial/s5501/scheduler/status
GET http://localhost:8001/api/esocial/s2500/scheduler/status
```

### 10.3 Relatórios

```http
# Relatório PDF de um processo
GET http://localhost:8001/api/relatorios/resumo/{evt_cont_proc_id}/pdf

# Planilha DCTFWeb
GET http://localhost:8001/api/relatorios/resumo/{evt_cont_proc_id}/dctfweb
```

---

## 11. Endpoints de Consulta/Referência

### 11.1 Tabelas de Referência (para validação)

| Endpoint | Dados fornecidos |
|----------|------------------|
| `GET /tabcrprev/` | Códigos de Receita Previdenciária |
| `GET /tipodepen/` | Tipos de Dependente IRRF |
| `GET /api/fae/` | FAE com alíquotas |
| `GET /tabelas/cnae/` | Tabela CNAE completa |
| `GET /tabelas/cnae/opcoes/{codcnae}` | FPAS para um CNAE específico |
| `GET /tabelas/fpas/` | Tabela FPAS com percentuais |
| `GET /api/ibge/municipios` | Municípios com código IBGE |

### 11.2 Consultas SERPRO (validação externa)

| Endpoint | Dados fornecidos |
|----------|------------------|
| `GET /api/serpro/cpf/{cpf}` | Nome, situação, nascimento |
| `GET /api/serpro/cnpj/{cnpj}` | Razão social, natureza jurídica |
| `GET /api/serpro/simples/{cnpj}` | Optante Simples Nacional? |
| `GET /api/serpro/caepf/{cpf}` | CAEPF associado ao CPF |

### 11.3 Configuração do Ambiente

```http
GET http://localhost:8001/api/config/ambiente
# Retorna: {"ambiente": "2", "ambiente_label": "Produção Restrita", "url": "..."}
```

### 11.4 Certificado Ativo

```http
GET http://localhost:8001/api/certificado/ativo
# Retorna: {"id": 1, "cnpj": "...", "titular": "...", "validade": "2026-01-01", "ativo": true}
```

---

## 12. Configuração MCP e Ferramentas

### 12.1 MCP Tools Necessárias

Para o LLM operar o sistema via MCP, são necessárias as seguintes ferramentas:

| Tool MCP | Uso |
|----------|-----|
| `fetch_webpage` | Chamadas HTTP à API (GET/POST/PUT/DELETE) |
| `run_in_terminal` | Alternativa: cURL para chamadas com headers específicos |
| `read_file` | Ler documentos jurídicos de entrada |
| `create_file` | Salvar relatórios/logs de processamento |
| `mcp_filesystem_read_file` | Ler arquivos XML gerados para inspeção |

### 12.2 Exemplo de Tool Chain via MCP

```python
# 1. Autenticar
result = fetch_webpage("http://localhost:8001/token", 
                       method="POST", 
                       body="username=admin&password=admin123",
                       headers={"Content-Type": "application/x-www-form-urlencoded"})
token = result.json()["access_token"]

# 2. Verificar empresa
result = fetch_webpage("http://localhost:8001/api/companies?search=59546515000134",
                       headers={"Authorization": f"Bearer {token}"})

# 3. Salvar draft S-2500
draft_data = {...}  # JSON completo
result = fetch_webpage("http://localhost:8001/api/s2500/draft",
                       method="POST",
                       body=json.dumps(draft_data),
                       headers={
                         "Authorization": f"Bearer {token}",
                         "Content-Type": "application/json"
                       })
draft_id = result.json()["id"]

# 4. Pipeline: generate → sign → send
fetch_webpage(f"http://localhost:8001/api/s2500/generate/{draft_id}", method="POST", ...)
fetch_webpage(f"http://localhost:8001/api/s2500/sign/{draft_id}", method="POST", ...)
fetch_webpage(f"http://localhost:8001/api/s2500/send/{draft_id}", method="POST", ...)
```

### 12.3 Usando cURL via Terminal

```bash
# Autenticar
TOKEN=$(curl -s -X POST http://localhost:8001/token \
  -d "username=admin&password=admin123" | jq -r .access_token)

# Criar draft
curl -s -X POST http://localhost:8001/api/s2500/draft \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d @draft_s2500.json

# Pipeline
curl -s -X POST http://localhost:8001/api/s2500/generate/3 \
  -H "Authorization: Bearer $TOKEN"

curl -s -X POST http://localhost:8001/api/s2500/sign/3 \
  -H "Authorization: Bearer $TOKEN"

curl -s -X POST http://localhost:8001/api/s2500/send/3 \
  -H "Authorization: Bearer $TOKEN"
```

---

## 13. Checklist de Implementação

### 13.1 Setup Inicial (uma vez)

- [ ] Backend rodando em `http://localhost:8001`
- [ ] Certificado digital A1 (.pfx) instalado via `/api/certificado/upload`
- [ ] Empresa cadastrada com CNPJ correto
- [ ] Usuário admin criado com token válido
- [ ] Ambiente configurado (produção ou produção restrita)

### 13.2 Para cada Documento Processado

- [ ] **Extrair** dados do documento (LLM prompt)
- [ ] **Validar** CNPJ/CPF via SERPRO
- [ ] **Verificar** empresa e funcionário existem no sistema
- [ ] **Salvar** draft S-2500 via `POST /api/s2500/draft`
- [ ] **Gerar** XML via `POST /api/s2500/generate/{id}`
- [ ] **Assinar** via `POST /api/s2500/sign/{id}`
- [ ] **Enviar** via `POST /api/s2500/send/{id}`
- [ ] **Consultar** retorno via `GET /api/s2500/consultar/{id}`
- [ ] **Baixar** S-5501 via `POST /api/s2500/baixar-retorno/{id}`
- [ ] Se S-2501 necessário:
  - [ ] **Criar** evento via `POST /evtcontproc/`
  - [ ] **Calcular** tributos via `POST /calculate/{cpf}`
  - [ ] **Gerar** XML S-2501 via `POST /api/esocial/s2501/generate`
  - [ ] **Assinar** + **Enviar** + **Consultar**
- [ ] **Verificar** retorno S-5501 para erros
- [ ] Se rejeição: **retificar** e re-enviar

### 13.3 Endpoints por Ordem de Importância

| Prioridade | Endpoint | Uso |
|:----------:|----------|-----|
| 🔴 1 | `POST /token` | Autenticação |
| 🔴 2 | `POST /api/s2500/draft` | Salvar dados do processo |
| 🔴 3 | `POST /api/s2500/generate/{id}` | Gerar XML |
| 🔴 4 | `POST /api/s2500/sign/{id}` | Assinar |
| 🔴 5 | `POST /api/s2500/send/{id}` | Enviar ao governo |
| 🟡 6 | `GET /api/s2500/consultar/{id}` | Verificar resultado |
| 🟡 7 | `POST /api/s2500/baixar-retorno/{id}` | Retorno S-5501 |
| 🟡 8 | `POST /evtcontproc/` | Criar S-2501 |
| 🟡 9 | `POST /api/esocial/s2501/generate` | Gerar XML S-2501 |
| 🟢 10 | `GET /api/serpro/cpf/{cpf}` | Validar CPF |
| 🟢 11 | `GET /api/ibge/municipios` | Código município |
| 🟢 12 | `GET /tabcrprev/` | Códigos receita |
| 🟢 13 | `POST /api/s2500/reset-status/{id}` | Resetar para re-envio |
| 🟢 14 | `POST /api/esocial/s3500/generate` | Excluir evento |

---

## Apêndice A: Mapa Visual de Integração

```
┌─────────────────────────────────────────────────────────────────────┐
│                         LLM + MCP                                   │
│                                                                     │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐      │
│  │ EXTRAIR  │───→│ VALIDAR  │───→│ MONTAR   │───→│ EXECUTAR │      │
│  │ dados do │    │ SERPRO/  │    │ JSON     │    │ pipeline │      │
│  │ documento│    │ IBGE     │    │ draft    │    │ API      │      │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘      │
│                                                       │             │
└───────────────────────────────────────────────────────┼─────────────┘
                                                        │
                 ┌──────────────────────────────────────┼──────┐
                 │          FastAPI Backend              │      │
                 │                                      ▼      │
                 │  /token → /draft → /generate → /sign → /send│
                 │                                      │      │
                 └──────────────────────────────────────┼──────┘
                                                        │
                 ┌──────────────────────────────────────┼──────┐
                 │      eSocial WebService              │      │
                 │                                      ▼      │
                 │  SOAP → protocolo → S-5501 retorno          │
                 └─────────────────────────────────────────────┘
```

---

## Apêndice B: Campos eSocial - Referência Rápida

### Códigos de Tipo de Contrato (tpContr)

| Código | Descrição |
|--------|-----------|
| 1 | Trabalhador com vínculo de emprego (CLT) |
| 2 | Trabalhador avulso |
| 3 | Diretor não empregado |
| 4 | Empregado doméstico |
| 5 | Menor aprendiz |
| 6 | Trabalhador temporário |
| 7 | Contribuinte individual |
| 9 | Outros/Sem vínculo reconhecido |

### Categorias (codCateg) Mais Comuns

| Código | Descrição |
|--------|-----------|
| 101 | Empregado geral |
| 102 | Empregado rural |
| 103 | Empregado de empresa de trabalho temporário |
| 104 | Empregado de empresa de coop. de trabalho |
| 201 | Trabalhador avulso - portuário |
| 701 | Contribuinte individual - autônomo |

### Ambiente (tpAmb)

| Código | Descrição | URL |
|--------|-----------|-----|
| 1 | Produção | `webservices.esocial.gov.br` |
| 2 | Produção Restrita | `webservices.producaorestrita.esocial.gov.br` |

---

*Documento gerado por varredura completa do codebase e análise dos fluxos de integração.*
*Sistema eSocial S-2500/S-2501 — Branch feature/mongodb-to-sqlite*
*Preparado para integração LLM via MCP (Model Context Protocol)*
