# Relatório Comparativo: Repositório WebService S-2500 vs S-2501

> **Documento de caráter de relatório — nenhum código foi alterado.**  
> **Data**: 02/03/2026

---

## 1. Visão Geral dos Fluxos

### Fluxo S-2500 (Processo Trabalhista)

```mermaid
flowchart LR
    A[👤 Seleciona CPF] --> B[📄 Gerar XML]
    B --> C[✍️ Assinar]
    C --> D[📤 Enviar]
    D --> E[⏳ Aguarda 5s]
    E --> F[📥 Baixa S-5501]
    F --> G[↗️ Redireciona S-2501]

    style A fill:#e3f2fd
    style B fill:#fff3e0
    style C fill:#fce4ec
    style D fill:#e8f5e9
    style F fill:#f3e5f5
    style G fill:#ffecb3
```

### Fluxo S-2501 (Tributos)

```mermaid
flowchart LR
    A[👤 Seleciona CPF] --> V{S-2500 = Processado?}
    V -->|Não| X[🚫 Bloqueia → volta S-2500]
    V -->|Sim| B[📄 Gerar XML]
    B --> R{Retificação?}
    R -->|Sim, sem alteração| Y[🚫 Bloqueia]
    R -->|Sim, com alteração| C[✍️ Assinar]
    R -->|Não| C
    C --> D[📤 Enviar]
    D --> E[⏳ Aguarda 5s]
    E --> F[📥 Baixa S-5501 + Parse]

    style A fill:#e3f2fd
    style V fill:#fff9c4
    style B fill:#fff3e0
    style C fill:#fce4ec
    style D fill:#e8f5e9
    style F fill:#f3e5f5
    style X fill:#ffcdd2
    style Y fill:#ffcdd2
```

---

## 2. Arquitetura Atual — Lado a Lado

```mermaid
graph TB
    subgraph S2500["S-2500"]
        FE1[ReposWebServiceS2500.js<br/>2.584 linhas] --> API1["/api/s2500/*"]
        API1 --> DB1[(S2500Draft<br/>+ 5 tabelas normalizadas)]
        API1 --> GEN1["generate_s2500_xml_from_tables()"]
        GEN1 --> DISK1[("Repositorio_XML/S2500/")]
    end

    subgraph S2501["S-2501"]
        FE2[ReposWebService.js<br/>4.429 linhas] --> API2["/api/esocial/*<br/>/repos-webservice/*"]
        API2 --> DB2[(ReposWebService<br/>tabela flat)]
        API2 --> GEN2["generate_s2501_xml_parcelado()"]
        GEN2 --> DISK2[("Repositorio_XML/")]
    end

    SHARED["ESocialClient + XMLSignatureManager + CertificateManager"]
    API1 --> SHARED
    API2 --> SHARED
```

---

## 3. Diferenças Chave

### 3.1 Modelo de Dados

```mermaid
graph LR
    subgraph S2500_DB["S-2500: Modelo Normalizado"]
        DRAFT[S2500Draft] --> IE[S2500IdeEvento]
        DRAFT --> IEMP[S2500IdeEmpregador]
        DRAFT --> IP[S2500InfoProcesso]
        DRAFT --> IT[S2500IdeTrab]
        DRAFT --> IC[S2500InfoContr]
    end

    subgraph S2501_DB["S-2501: Modelo Flat"]
        RWS[ReposWebService<br/>1 tabela só]
        RWS --- NOTA["XML fica só em disco<br/>dados em tabelas separadas:<br/>IdeTrab, IdeEmpregador,<br/>EvtContProc, IdeProc"]
    end
```

| Aspecto | S-2500 | S-2501 |
|---------|--------|--------|
| **Tabela principal** | `S2500Draft` | `ReposWebService` |
| **Tabelas auxiliares** | 5 tabelas normalizadas (IdeEvento, IdeEmpregador, InfoProcesso, IdeTrab, InfoContr) | Tabelas independentes (IdeTrab, IdeEmpregador, EvtContProc, IdeProc) + tabelas de cálculo |
| **XML armazenado** | Campo `xml_gerado` no draft + disco | Apenas disco |
| **Status** | Lowercase strings (`draft`, `generated`, `signed`, `sent`, `processed`, `rejected`) | Uppercase letters (`G`, `A`, `S`, `PS`, `RS`, `RJ`, `E`) |
| **ID do registro** | UUID (mostra últimos 6 chars) | Integer auto-increment |

### 3.2 Endpoints

| Operação | S-2500 | S-2501 |
|----------|--------|--------|
| **Listar** | `GET /api/s2500/drafts` | `GET /repos-webservice/` |
| **Por CPF** | `GET /api/s2500/draft/by-cpf/{cpf}` | `GET /repos-webservice/{cpf}` |
| **Gerar** | `POST /api/s2500/generate/{id}` (JSON) | `POST /api/esocial/s2501/generate` (FormData) |
| **Assinar** | `POST /api/s2500/sign/{id}` | `POST /api/esocial/assinar/{id}` |
| **Enviar** | `POST /api/s2500/send/{id}` | `POST /api/esocial/enviar/{id}` |
| **Consultar** | `GET /api/s2500/consultar/{id}` | Via `/api/esocial/retorno/{id}` |
| **Deletar** | `DELETE /api/s2500/draft/{id}` | `DELETE /repos-webservice/{id}` |

### 3.3 Funcionalidades Exclusivas

```mermaid
graph TB
    subgraph ONLY_2500["⚡ Só no S-2500"]
        A1["Seleção explícita de Assinante"]
        A2["AssinanteSelector component"]
        A3["Reset de status"]
        A4["Redirecionamento automático → S-2501"]
    end

    subgraph ONLY_2501["⚡ Só no S-2501"]
        B1["Retificação com comparação de dados"]
        B2["Parcelamento (múltiplos XMLs)"]
        B3["Pré-validação: S-2500 deve estar Processado"]
        B4["Herda assinante do S-2500"]
        B5["Parse completo S-5501 em 4 tabelas"]
        B6["Coluna Tipo (E/R/D/C)"]
        B7["S-2555 Consolidação"]
    end
```

### 3.4 Busca por CPF

```mermaid
sequenceDiagram
    participant U as Usuário
    participant FE as Frontend
    participant BE as Backend

    Note over U,BE: S-2500 — Filtragem CLIENT-SIDE
    U->>FE: Digita CPF
    FE->>BE: GET /api/s2500/drafts (TODOS)
    BE-->>FE: [{draft1}, {draft2}, ...]
    FE->>FE: Filtra .cpfTrab.includes(cpf)

    Note over U,BE: S-2501 — Filtragem SERVER-SIDE
    U->>FE: Digita CPF
    FE->>BE: GET /repos-webservice/{cpf}
    BE->>BE: WHERE cpfTrab = cpf
    BE-->>FE: [registros filtrados]
```

### 3.5 Tratamento S-5501 (Retorno)

| Aspecto | S-2500 | S-2501 |
|---------|--------|--------|
| **Armazenamento** | Campo `s5501_xml` inline no draft | 4 tabelas: `RetornoS5501`, `RetornoS5501Tributo`, `RetornoS5501Contrib`, `RetornoS5501IRRF` |
| **Parse** | Mínimo (salva XML bruto) | Completo (extrai tributos, contribuições, IRRF) |
| **Visualização** | Via XML bruto | Modal dedicado com dados parseados |

---

## 4. Análise: Unificar num Modelo Único (baseado no S-2500)

### 4.1 O que seria o modelo unificado

```mermaid
graph TB
    subgraph PROPOSTA["Modelo Unificado Proposto"]
        COMP["ReposWebServiceUnificado.js"] --> API["Endpoints unificados<br/>/api/repos/{evento}/*"]
        API --> DB["Tabela única ReposDraft<br/>com campo 'evento' (S2500/S2501)"]
        API --> GEN["Gerador XML por tipo"]
    end
```

### 4.2 Nível de Dificuldade

```
┌─────────────────────────────────────────────────────┐
│              DIFICULDADE GERAL: 🔴 ALTA             │
│                                                      │
│  Frontend:  ████████░░  8/10  (~3 semanas)          │
│  Backend:   ███████░░░  7/10  (~2 semanas)          │
│  Testes:    █████████░  9/10  (~2 semanas)          │
│  Risco:     ████████░░  8/10                        │
│                                                      │
│  TOTAL ESTIMADO: ~7 semanas                         │
└─────────────────────────────────────────────────────┘
```

### 4.3 O que quebraria / Riscos por área

#### 🔴 CRÍTICO — Alto risco de quebra

| Área | Problema | Detalhe |
|------|----------|---------|
| **Status incompatíveis** | S-2500 usa lowercase (`generated`), S-2501 usa uppercase (`G`) | Toda lógica de botões, badges, cores depende dos status. Unificar requer migrar banco + mudar TODAS as comparações nos 2 componentes + backend |
| **Parcelamento** | S-2501 gera N XMLs por registro, S-2500 gera 1 | Tabela unificada precisaria suportar 1:N (um registro pai → N XMLs filhos). Muda toda a lógica de listagem, assinatura individual, envio individual |
| **Retificação** | S-2501 compara dados antes de gerar, bloqueia se igual | S-2500 não tem isso. Adicionar no modelo unificado sem quebrar S-2500 exigiria flags condicionais por tipo de evento |
| **Pré-validação cruzada** | S-2501 checa se S-2500 está `processed` antes de gerar/enviar | Se unificar, a lógica de dependência entre eventos fica circular — o componente referencia a si mesmo |

#### 🟠 MODERADO — Precisa refatorar

| Área | Problema | Detalhe |
|------|----------|---------|
| **Assinante** | S-2500 tem seleção explícita, S-2501 herda | Modal de geração teria que ser condicional: se S-2500 → mostra selector, se S-2501 → herda. Complexidade no UX |
| **Endpoints totalmente diferentes** | `/api/s2500/*` vs `/api/esocial/*` vs `/repos-webservice/*` | Unificar os 23+ endpoints requer refatorar o backend inteiro. Rotas, modelos Pydantic, SQLAlchemy |
| **Modelo de dados** | S-2500 = `S2500Draft` normalizado, S-2501 = `ReposWebService` flat | Criar modelo unificado requer migração de dados existentes. Qualquer erro = perda de dados de produção |
| **Tabela do repositório** | S-2501 tem coluna "Tipo" (E/R/D/C), S-2500 não | Coluna extra condicional ou sempre presente mas vazia no S-2500 |
| **Redirecionamento S-2500→S-2501** | Hoje o S-2500 redireciona para S-2501 após envio | Com componente unificado, essa navegação muda completamente |

#### 🟡 BAIXO — Ajustes menores

| Área | Problema | Detalhe |
|------|----------|---------|
| **Filtragem CPF** | Client-side (S-2500) vs Server-side (S-2501) | Padronizar para server-side é viável mas precisa novo endpoint S-2500 |
| **ID do registro** | UUID (S-2500) vs Integer (S-2501) | Padronizar para UUID ou Integer, migrar dados |
| **Auto-refresh** | Ambos já usam 5s interval | Sem impacto |
| **S-5501 armazenamento** | Inline (S-2500) vs Parse completo (S-2501) | Padronizar para parse completo, adicionar 4 tabelas para S-2500 |

### 4.4 Diagrama de Risco

```mermaid
graph TD
    INICIO["Unificar Repos WebService"] --> STATUS
    INICIO --> PARCEL
    INICIO --> RETIF
    INICIO --> ENDPOINTS
    INICIO --> DB

    STATUS["🔴 Unificar Status<br/>lowercase ↔ uppercase<br/>RISCO: Toda UI de badges quebra"]
    PARCEL["🔴 Suportar Parcelamento<br/>1 registro = N XMLs<br/>RISCO: Listagem, assinatura, envio"]
    RETIF["🔴 Retificação condicional<br/>Só S-2501 compara dados<br/>RISCO: Lógica condicional complexa"]
    ENDPOINTS["🟠 Refatorar 23+ endpoints<br/>3 prefixos → 1 unificado<br/>RISCO: Qualquer typo = 500"]
    DB["🟠 Migrar banco<br/>2 modelos → 1<br/>RISCO: Perda de dados"]

    STATUS --> QUEBRA["💥 O que quebra"]
    PARCEL --> QUEBRA
    RETIF --> QUEBRA
    ENDPOINTS --> QUEBRA
    DB --> QUEBRA

    QUEBRA --> Q1["Tabela de registros inteira"]
    QUEBRA --> Q2["Botões condicionais (gerar/assinar/enviar)"]
    QUEBRA --> Q3["Fluxo S-2500 → S-2501"]
    QUEBRA --> Q4["Geração XML (2 funções diferentes)"]
    QUEBRA --> Q5["Todos os testes E2E existentes"]
```

### 4.5 Comparativo: Manter Separado vs Unificar

```
MANTER SEPARADO (atual)          UNIFICAR
─────────────────────────        ─────────────────────────
✅ Funciona hoje                  ❌ ~7 semanas de trabalho
✅ Sem risco de quebra            ❌ Alto risco de regressão
✅ Cada evento evolui sozinho     ❌ Mudança num afeta outro
❌ Código duplicado (~40%)        ✅ DRY — código centralizado
❌ 2 componentes grandes          ✅ 1 componente parametrizado
❌ Manutenção em 2 lugares        ✅ Manutenção centralizada
❌ Padrões inconsistentes         ✅ Padrões únicos
```

### 4.6 Recomendação

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│  📋 RECOMENDAÇÃO: NÃO UNIFICAR AGORA                       │
│                                                              │
│  Motivos:                                                    │
│  1. Sistema funciona e está em produção                      │
│  2. Risco de regressão é altíssimo (7K+ linhas de frontend) │
│  3. Custo-benefício não justifica (~7 semanas)              │
│  4. Parcelamento e Retificação são fundamentalmente          │
│     diferentes e forçar num modelo único gera complexidade   │
│                                                              │
│  Alternativa viável: EXTRAIR COMPONENTES COMPARTILHADOS     │
│  - AssinanteSelector ✅ (já existe)                          │
│  - StatusBadge (unificar badges de status)                   │
│  - XMLActionButtons (botões gerar/assinar/enviar)           │
│  - CpfSearchDropdown (busca por CPF)                        │
│  - DebugPanel (painel de ocorrências)                       │
│  → Reduz duplicação ~30% SEM quebrar nada                   │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 5. Resumo Visual Final

```mermaid
graph LR
    subgraph HOJE["Como Está Hoje"]
        S2500_C["ReposWebServiceS2500.js<br/>2.584 linhas"] ---|endpoints distintos| BE1["Backend S-2500<br/>11 endpoints"]
        S2501_C["ReposWebService.js<br/>4.429 linhas"] ---|endpoints distintos| BE2["Backend S-2501<br/>12 endpoints"]
    end

    subgraph IDEAL["Alternativa Segura"]
        SHARED_C["Componentes Compartilhados<br/>StatusBadge, CpfSearch,<br/>XMLButtons, DebugPanel"]
        S2500_R["ReposS2500 (enxuto)"] --> SHARED_C
        S2501_R["ReposS2501 (enxuto)"] --> SHARED_C
    end

    HOJE -->|"Refatoração gradual<br/>sem quebrar nada"| IDEAL
```

---

*Relatório gerado em 02/03/2026 — Apenas para análise. Nenhum código foi alterado.*
