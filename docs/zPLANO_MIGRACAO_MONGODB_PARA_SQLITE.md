# 🔄 PLANO DE MIGRAÇÃO: MongoDB → SQLite (Completo)

> **Versão**: 1.0  
> **Data**: 11 de Fevereiro de 2026  
> **Autor**: Copilot (Opus 4.6)  
> **Branch Base**: `main` (MongoDB + SQLite)  
> **Objetivo**: Eliminar MongoDB e usar APENAS SQLite para todo o sistema  

---

## 📋 ÍNDICE

1. [Situação Atual](#1-situação-atual)
2. [O Que Existe no MongoDB](#2-o-que-existe-no-mongodb)
3. [O Que Existe no SQLite](#3-o-que-existe-no-sqlite)
4. [Plano de Migração em 3 Fases](#4-plano-de-migração-em-3-fases)
5. [FASE 1: Criar Tabelas Novas no SQLite](#5-fase-1-criar-tabelas-novas-no-sqlite)
6. [FASE 2: Migrar Dados MongoDB → SQLite](#6-fase-2-migrar-dados-mongodb--sqlite)
7. [FASE 3: Alterar Código Python](#7-fase-3-alterar-código-python)
8. [Mapeamento Endpoint por Endpoint](#8-mapeamento-endpoint-por-endpoint)
9. [Arquivos que Precisam Mudar](#9-arquivos-que-precisam-mudar)
10. [Arquivos que Serão Removidos](#10-arquivos-que-serão-removidos)
11. [Riscos e Decisões](#11-riscos-e-decisões)
12. [Perguntas Para Você Decidir](#12-perguntas-para-você-decidir)
13. [Checklist de Execução](#13-checklist-de-execução)
14. [Estimativa de Trabalho](#14-estimativa-de-trabalho)
15. [Plano de Rollback](#15-plano-de-rollback)

---

---

---

# 1. SITUAÇÃO ATUAL

## 1.1 Arquitetura Hoje (Branch `main`)

```
┌──────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                             │
│                      http://localhost:3000                           │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│                          BACKEND (FastAPI)                           │
│                       http://localhost:8001                          │
│                         main.py (7.481 linhas)                       │
│                         98 endpoints                                 │
└──────────────────────────────────────────────────────────────────────┘
         │                                    │
         ▼                                    ▼
┌─────────────────────┐          ┌─────────────────────────┐
│  MongoDB (7.x)      │          │   SQLite (s2501.db)     │
│  esocial_system     │          │                         │
│                     │          │  42 tabelas             │
│  6 collections:     │          │  S-2501, S-2555, S-3500 │
│  • s2500_drafts     │          │  S-5501, Cálculos       │
│  • serpro_cache     │          │  Usuários, Logs         │
│  • serpro_cpf_cache │          │  Certificados           │
│  • serpro_simples.. │          │  Empresas, Funcionários │
│  • serpro_caepf_..  │          │  Parcelamento           │
│  • s2500_worker_..  │          │  CNAE, FPAS, FAE        │
│  • cpf_consultas_.. │          │  ReposWebService        │
│  [OPCIONAL]         │          │  [SEMPRE ATIVO]         │
└─────────────────────┘          └─────────────────────────┘
```

## 1.2 Resumo do Problema

O MongoDB é:
- ❌ Uma **dependência extra** que precisa estar rodando (serviço Windows ou Docker)
- ❌ **Opcional** com fallback - se cair, S-2500 não funciona
- ❌ **Complexidade desnecessária** para o volume de dados do sistema
- ❌ **Duas formas de acesso a dados** (PyMongo sync + Motor async) no mesmo sistema
- ❌ **Difícil de fazer backup** comparado ao SQLite (que é só um arquivo)

## 1.3 Objetivo da Migração

```
ANTES:  MongoDB (6 collections) + SQLite (42 tabelas) = 2 bancos
DEPOIS: SQLite (42 tabelas + ~7 tabelas novas)         = 1 banco só
```

**Benefícios:**
- ✅ Sem dependência externa (MongoDB)
- ✅ Backup = copiar 1 arquivo `.db`
- ✅ Zero configuração de banco
- ✅ Funciona offline, sempre
- ✅ Código mais simples (só SQLAlchemy, sem PyMongo/Motor)

---

---

---

# 2. O QUE EXISTE NO MONGODB

## 2.1 Database: `esocial_system`

O MongoDB na branch `main` tem **7 collections** reais usadas no código:

### 📋 Collection 1: `s2500_drafts`
**Tamanho estimado**: Depende do uso (cada draft ~5-30KB)  
**Tipo de dados**: Documentos JSON (NoSQL, sem schema fixo)  
**Endpoints que usam**: 10 endpoints diretos  

```
Estrutura típica de um documento s2500_drafts:
{
    "_id": ObjectId("..."),
    "formData": {
        "ideEvento": {
            "indRetif": "1",
            "nrRecibo": "",
            "tpAmb": "2",
            "procEmi": "1",
            "verProc": "1.0"
        },
        "ideEmpregador": {
            "tpInsc": "1",
            "nrInsc": "12345678000190"
        },
        "infoProcesso": {
            "origem": "1",
            "nrProcTrab": "1234567-89-2020-5-01-0001",
            "obsProcTrab": "Observação",
            "tpTrib": "1",
            "codVara": "0001",
            "codMunic": "3550308",
            "ufVara": "SP"
        },
        "ideTrab": {
            "cpfTrab": "12345678901",
            "nmTrab": "João da Silva",
            "dtNascto": "1990-01-15"
        },
        "infoContr": [
            {
                "tpContr": "1",
                "indContr": "S",
                "dtAdmOrig": "2020-01-01",
                "indReint": "N",
                "indCateg": "N",
                "indNatAtiv": "N",
                "indMotDeslig": "N",
                "matricula": "12345",
                "codCateg": "101",
                "dtInicio": "2020-01-01",
                "ideEstab": {
                    "tpInsc": "1",
                    "nrInsc": "12345678000190"
                },
                "infoVlr": {
                    "compIni": "2020-01",
                    "compFim": "2023-06",
                    "repercProc": "1",
                    "vrRemun": "5000.00",
                    "vrSalFx": "3000.00"
                },
                "mudCategAtiv": [],
                "unicContr": []
            }
        ]
    },
    "status": "draft",           // draft, generated, signed, sent, processed, rejected, error
    "xmlGerado": "<eSocial>...</eSocial>",   // XML S-2500 gerado
    "xmlAssinado": "<eSocial>...</eSocial>", // XML assinado com certificado
    "xmlRetorno": "<eSocial>...</eSocial>",  // XML de retorno do eSocial
    "nrRecibo": "1.2.202601...",             // Número do recibo
    "protocolo": "1.2.202601...",            // Protocolo de envio
    "createdAt": ISODate("2026-01-27T18:02:45Z"),
    "updatedAt": ISODate("2026-01-29T16:22:03Z"),
    "username": "admin_test",
    "company_id": "...",
    "employee_id": "...",
    "nrProcTrab": "1234567-89-2020-5-01-0001",
    "cpfTrab": "12345678901",
    "nmTrab": "João da Silva",
    "nrInsc": "12345678000190",
    "ocorrencias": [],                       // Erros retornados pelo eSocial
    "retorno_completo": { ... }              // Retorno completo parseado
}
```

**⚠️ PONTO CRÍTICO**: O `formData` é um JSON aninhado com profundidade variável. 
No MongoDB isso é natural (document store). No SQLite, temos 2 opções:
1. Guardar como **JSON TEXT** numa coluna (simples mas não permite queries SQL)
2. Criar **tabelas relacionais** (complexo mas permite queries)

---

### 📋 Collection 2: `serpro_cache` (Cache CNPJ)
**Tempo de vida**: 90 dias (TTL)  
**Endpoints que usam**: `GET /api/serpro/cnpj/{cnpj}`  

```json
{
    "_id": ObjectId("..."),
    "cnpj": "12345678000190",
    "data": {
        "ni": "12345678000190",
        "dataAbertura": "2015-03-20",
        "razaoSocial": "EMPRESA EXEMPLO LTDA",
        "situacao": {
            "codigo": "2",
            "data": "2015-03-20",
            "motivo": ""
        },
        "naturezaJuridica": {
            "codigo": "2062",
            "descricao": "SOCIEDADE EMPRESÁRIA LIMITADA"
        },
        "cnaePrincipal": {
            "codigo": "6202300",
            "descricao": "DESENVOLVIMENTO E LICENCIAMENTO DE PROGRAMAS"
        },
        "endereco": { ... },
        "telefones": [ ... ],
        "emails": [ ... ]
    },
    "cached_at": ISODate("2026-01-27T..."),
    "cached_by": "admin_test",
    "source": "SERPRO_API"
}
```

---

### 📋 Collection 3: `serpro_cpf_cache` (Cache CPF)
**Tempo de vida**: Sem TTL explícito (permanente?)  
**Endpoints que usam**: `GET /api/serpro/cpf/{cpf}`  

```json
{
    "_id": ObjectId("..."),
    "cpf": "12345678901",
    "data": {
        "ni": "12345678901",
        "nome": "JOAO DA SILVA",
        "nascimento": "15011990",
        "situacao": {
            "codigo": "0",
            "descricao": "Regular"
        }
    },
    "cached_at": ISODate("2026-01-27T..."),
    "cached_by": "admin_test"
}
```

---

### 📋 Collection 4: `serpro_simples_cache` (Cache Simples Nacional)
**Tempo de vida**: Sem TTL explícito (permanente?)  
**Endpoints que usam**: `GET /api/serpro/simples/{cnpj}`  + consulta de Simples no endpoint da empresa  

```json
{
    "_id": ObjectId("..."),
    "cnpj": "12345678000190",
    "data": {
        "ni": "12345678000190",
        "optanteSimplesNacional": true,
        "dataOpcaoSimplesNacional": "2020-01-01",
        "optanteMEI": false,
        "situacaoEspecial": ""
    },
    "cached_at": ISODate("2026-01-27T..."),
    "cached_by": "admin_test"
}
```

---

### 📋 Collection 5: `serpro_caepf_cache` (Cache CAEPF)
**Tempo de vida**: Sem TTL explícito  
**Endpoints que usam**: `GET /api/serpro/caepf/{cpf}`  

```json
{
    "_id": ObjectId("..."),
    "cpf": "12345678901",
    "data": {
        "caepf_list": [
            {
                "numero": "123.456.789/0001-00",
                "tipo": "1",
                "descricaoTipo": "Contribuinte Individual",
                "situacao": "Ativo"
            }
        ]
    },
    "cached_at": ISODate("2026-01-27T..."),
    "cached_by": "admin_test"
}
```

---

### 📋 Collection 6: `s2500_worker_cache` (Cache Worker S-2500 → S-2501)
**Tempo de vida**: 90 dias (TTL)  
**Endpoints que usam**: `GET/DELETE /api/s2500/cache/{cpf}`, `GET /api/s2500/cache`  

```json
{
    "_id": ObjectId("..."),
    "cpf": "12345678901",
    "company_id": "...",
    "nrProcTrab": "1234567-89-2020-5-01-0001",
    "nmTrab": "JOAO DA SILVA",
    "dtNascto": "1990-01-15",
    "nrInsc": "12345678000190",
    "worker_data": {
        "cpfTrab": "12345678901",
        "nmTrab": "JOAO DA SILVA",
        "contratoInfo": { ... }
    },
    "cached_at": ISODate("2026-01-29T..."),
    "expires_at": ISODate("2026-04-29T..."),
    "source": "s2500_draft_save"
}
```

**Índices MongoDB criados nesta collection:**
- `(cpf, company_id)` → UNIQUE
- `expires_at` → TTL (expiração automática)
- `company_id`
- `nrProcTrab`

---

### 📋 Collection 7: `cpf_consultas_extras` (Cache Consulta Extra CAEPF + Simples)
**Tempo de vida**: 30 dias  
**Endpoints que usam**: Router `/api/consulta-extra/{cpf}`  
**Arquivo**: `services/caepf_simples_service.py`

```json
{
    "_id": ObjectId("..."),
    "cpf": "12345678901",
    "caepf": {
        "encontrado": true,
        "lista_caepf": [{ ... }],
        "total": 1
    },
    "simples_nacional": {
        "cnpj_mei": "12345678000190",
        "optante_simples": true,
        "optante_mei": false,
        "situacao": "Ativo"
    },
    "consultado_em": "2026-01-27T...",
    "cache_valido_ate": "2026-02-26T..."
}
```

---

### 📋 Collections DECLARADAS (no `Collections` enum) mas NÃO USADAS no main.py:

| Collection | Status | Motivo |
|------------|--------|--------|
| `esocial_events` | ⚠️ Usado apenas no `scheduler_s2500.py` | Eventos já enviados |
| `s2501_events` | ❌ Não usado no main | Apenas índices criados |
| `s2501_drafts` | ❌ Não usado no main | Apenas índices criados |
| `users` | ❌ Não usado no main | Auth usa SQLite `users` |
| `certified_companies` | ❌ Não usado no main | Apenas índices criados |
| `employee_registrations` | ❌ Não usado no main | Apenas declarado |
| `employer_registrations` | ❌ Não usado no main | Apenas declarado |
| `audit_logs` | ❌ Não usado no main | Logs usam SQLite `user_logs` |
| `api_credentials` | ❌ Não usado no main | Apenas declarado |

**👆 CONCLUSÃO**: Muitas collections foram DECLARADAS mas NUNCA usadas. 
O MongoDB real na `main` usa apenas **7 collections ativas** + `esocial_events` no scheduler.

---

---

---

# 3. O QUE EXISTE NO SQLITE

## 3.1 Banco: `s2501.db`

**Localização**: `python-backend/s2501.db`  
**ORM**: SQLAlchemy 2.x  
**Modo**: WAL (Write-Ahead Logging) para concorrência  
**Timeout**: 60 segundos  

### 42 Tabelas existentes:

```
📁 TABELAS PRINCIPAIS (Tributos S-2501)
├── ide_empregadors       → Dados do empregador (CNPJ, CNAE, FAE)
├── ide_procs             → Dados do processo judicial
├── ide_eventos           → Eventos do eSocial
├── evt_cont_procs        → Eventos de contribuição processual
├── ide_trabs             → Dados do trabalhador (CPF, nome)
├── calc_tribs            → Cálculos tributários por período
├── info_cr_contribs      → Contribuições previdenciárias
├── info_crirfs           → Informações IRRF
├── info_irs              → Detalhes do IR
├── rend_isen0561s        → Rendimentos isentos Lei 0561
├── info_rras             → Rendimentos Recebidos Acumuladamente
├── desp_proc_juds        → Despesas processuais judiciais
├── ide_advs              → Advogados
├── ded_depens            → Deduções de dependentes
├── pen_alims             → Pensão alimentícia
├── info_proc_rets        → Processos de retenção
├── info_valores          → Valores de processos
├── ded_susps             → Deduções suspensas
├── benef_pens            → Beneficiários de pensão
├── info_ir_complems      → Complementos de IR
├── info_deps             → Dependentes
│
📁 TABELAS DE RESULTADO DE CÁLCULO
├── ResultCalc            → Resultados dos cálculos
│
📁 TABELAS DE PARCELAMENTO
├── parcelamento          → Parcelamento previdenciário
├── info_crirfs_p         → Parcelamento IRRF contribuições
├── info_irs_p            → Parcelamento IRRF rendimentos
│
📁 TABELAS DE APOIO
├── tabCRPrev             → Códigos de Receita Previdenciária
├── tipo_depen            → Tipos de dependentes
├── cnae                  → Códigos CNAE (2835 registros)
├── fpas                  → Códigos FPAS (129 registros)
├── gilrat                → Alíquotas GILRAT
├── fae                   → Fator Acidentário (4 registros)
├── ajuste_gilrat         → Ajustes GILRAT por ano
├── cod_receita_inss      → Códigos de receita INSS
│
📁 TABELAS DE AUTENTICAÇÃO E LOGS
├── users                 → Usuários do sistema
├── user_logs             → Logs de auditoria
│
📁 TABELAS DE XML/WEBSERVICE
├── repos_web_service     → Repositório de envios XML
├── certificados          → Certificados digitais A1
│
📁 TABELAS DE RETORNO S-5501
├── retorno_s5501         → Retornos do eSocial
├── retorno_s5501_tributos → Tributos do retorno
├── retorno_s5501_contrib  → Contribuições do retorno
├── retorno_s5501_irrf     → IRRF do retorno
│
📁 TABELAS DE EMPRESAS/FUNCIONÁRIOS
├── (dentro do main.py como classes dinâmicas ou queries diretas)
└── Empresas e Funcionários gerenciados via endpoints
```

---

## 3.2 O Que NÃO VAMOS MEXER

**ABSOLUTAMENTE NENHUMA** alteração nas 42 tabelas existentes do SQLite.

O banco `s2501.db` continua exatamente como está. Nenhuma tabela será alterada, removida ou renomeada.

O que vamos fazer é **ADICIONAR** tabelas novas para receber os dados que estavam no MongoDB.

---

---

---

# 4. PLANO DE MIGRAÇÃO EM 3 FASES

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        PLANO GERAL DE MIGRAÇÃO                         │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  FASE 1: CRIAR TABELAS NOVAS NO SQLITE                                 │
│  ├── Criar modelos SQLAlchemy para s2500_drafts                         │
│  ├── Criar modelos SQLAlchemy para cache SERPRO                         │
│  ├── Criar modelos para s2500_worker_cache                              │
│  ├── Criar modelos para cpf_consultas_extras                            │
│  └── Testar que tabelas são criadas sem erro                            │
│                                                                         │
│  FASE 2: MIGRAR DADOS MONGODB → SQLITE                                 │
│  ├── Script Python que conecta no MongoDB                               │
│  ├── Lê todos os documentos de cada collection                          │
│  ├── Insere nos novos modelos SQLite                                    │
│  └── Valida contagem e integridade                                      │
│                                                                         │
│  FASE 3: ALTERAR CÓDIGO PYTHON                                          │
│  ├── Substituir chamadas MongoDB por SQLAlchemy nos endpoints           │
│  ├── Remover imports de motor/pymongo                                   │
│  ├── Remover mongodb_config.py, mongodb_safe.py                         │
│  ├── Remover auto-start MongoDB                                         │
│  ├── Atualizar startup/shutdown do FastAPI                              │
│  ├── Atualizar scheduler_s2500.py                                       │
│  ├── Atualizar services/caepf_simples_service.py                        │
│  ├── Atualizar routes/consulta_extra.py                                 │
│  └── Testar TODOS os endpoints                                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

---

---

# 5. FASE 1: CRIAR TABELAS NOVAS NO SQLITE

## 5.1 Decisão Arquitetural: Como Guardar o `formData` do S-2500?

### ❓ PERGUNTA IMPORTANTE PARA VOCÊ:

O `formData` do draft S-2500 é um JSON aninhado complexo com vários níveis:
```
formData
├── ideEvento (5 campos)
├── ideEmpregador (2 campos)
├── infoProcesso (7 campos)
├── ideTrab (3 campos)
└── infoContr (array de objetos com subobjetos aninhados)
```

**Existem 2 abordagens possíveis:**

---

### OPÇÃO A: Coluna JSON (Recomendada ⭐)

Guardar `formData` como **texto JSON** numa única coluna.

```python
class S2500Draft(Base):
    __tablename__ = "s2500_drafts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    form_data = Column(Text)        # ← JSON serializado como string
    status = Column(String(20))
    xml_gerado = Column(Text)
    xml_assinado = Column(Text)
    xml_retorno = Column(Text)
    nr_recibo = Column(String(100))
    protocolo = Column(String(100))
    username = Column(String(100))
    company_id = Column(String(100))
    employee_id = Column(String(100))
    nr_proc_trab = Column(String(50))
    cpf_trab = Column(String(11))
    nm_trab = Column(String(200))
    nr_insc = Column(String(14))
    ocorrencias = Column(Text)      # ← JSON array serializado
    retorno_completo = Column(Text)  # ← JSON serializado
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
```

**Prós:**
- ✅ **Migração simples**: `json.dumps(formData)` → coluna Text
- ✅ **Sem mudança no frontend**: Front manda e recebe JSON igual antes
- ✅ **Rápido de implementar**: 1 tabela, sem relacionamentos complexos
- ✅ **Flexível**: Se schema do formData mudar, não precisa alterar tabela
- ✅ **É exatamente o que o MongoDB fazia** - guardar um documento JSON

**Contras:**
- ❌ Não dá para fazer `SELECT * FROM s2500_drafts WHERE formData.ideTrab.cpfTrab = '123'`
- ❌ Mas: os campos mais buscados (cpf_trab, nr_proc_trab) ficam em colunas indexadas separadas

---

### OPÇÃO B: Tabelas Relacionais Normalizadas

Criar ~10 tabelas novas espelhando a estrutura do formData.

```
s2500_drafts
s2500_ide_evento
s2500_ide_empregador
s2500_info_processo
s2500_ide_trab
s2500_info_contr (array → tabela filha)
s2500_ide_estab
s2500_info_vlr
s2500_mud_categ_ativ
s2500_unic_contr
...
```

**Prós:**
- ✅ Queries SQL diretas em campos específicos
- ✅ Índices granulares

**Contras:**
- ❌ **Muito mais trabalho** (10+ tabelas, relationships SQLAlchemy)
- ❌ **Frontend precisaria mudar** serialização
- ❌ **Mais bugs potenciais** (JOINs complexos)
- ❌ **Desnecessário**: Ninguém faz query direta no formData

---

### 🎯 MINHA RECOMENDAÇÃO: Opção A (JSON)

**Motivo**: O MongoDB é literalmente um "document store" que guarda JSON. 
Guardar como JSON TEXT no SQLite replica EXATAMENTE o comportamento atual.
Os campos que precisam de busca (cpf, nrProcTrab, status) ficam em colunas indexadas.

**Você concorda com essa abordagem? Se não, qual prefere?**

---

## 5.2 Tabelas Novas Propostas

### Tabela 1: `s2500_drafts`

```python
class S2500Draft(Base):
    """Rascunhos/Eventos S-2500 (migrado do MongoDB s2500_drafts)"""
    __tablename__ = "s2500_drafts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # ID original do MongoDB (para manter referência)
    mongo_id = Column(String(50), nullable=True, unique=True)
    
    # Dados do formulário como JSON
    form_data = Column(Text, nullable=False)  # JSON completo do wizard
    
    # Campos indexados para busca rápida
    cpf_trab = Column(String(11), index=True)
    nm_trab = Column(String(200))
    nr_proc_trab = Column(String(50), index=True)
    nr_insc = Column(String(14), index=True)
    
    # Status do processo
    status = Column(String(20), default="draft", index=True)
    # Valores possíveis: draft, generated, signed, sent, processed, rejected, error
    
    # XMLs gerados
    xml_gerado = Column(Text, nullable=True)
    xml_assinado = Column(Text, nullable=True)
    xml_retorno = Column(Text, nullable=True)
    
    # Protocolo e recibo
    protocolo = Column(String(200), nullable=True)
    nr_recibo = Column(String(200), nullable=True)
    
    # Retorno do eSocial
    ocorrencias = Column(Text, nullable=True)       # JSON array
    retorno_completo = Column(Text, nullable=True)   # JSON completo do retorno
    
    # Metadados
    username = Column(String(100), index=True)
    company_id = Column(String(100), nullable=True, index=True)
    employee_id = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

**Índices**: cpf_trab, nr_proc_trab, nr_insc, status, username, company_id

---

### Tabela 2: `serpro_cache_cnpj`

```python
class SerproCacheCNPJ(Base):
    """Cache de consultas SERPRO CNPJ (migrado do MongoDB serpro_cache)"""
    __tablename__ = "serpro_cache_cnpj"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)          # JSON da resposta SERPRO
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
    source = Column(String(50), default="SERPRO_API")
```

---

### Tabela 3: `serpro_cache_cpf`

```python
class SerproCacheCPF(Base):
    """Cache de consultas SERPRO CPF (migrado do MongoDB serpro_cpf_cache)"""
    __tablename__ = "serpro_cache_cpf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)          # JSON da resposta SERPRO
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
```

---

### Tabela 4: `serpro_cache_simples`

```python
class SerproCacheSimples(Base):
    """Cache de consultas SERPRO Simples Nacional (migrado do MongoDB serpro_simples_cache)"""
    __tablename__ = "serpro_cache_simples"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)          # JSON da resposta SERPRO
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
```

---

### Tabela 5: `serpro_cache_caepf`

```python
class SerproCacheCAEPF(Base):
    """Cache de consultas SERPRO CAEPF (migrado do MongoDB serpro_caepf_cache)"""
    __tablename__ = "serpro_cache_caepf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)          # JSON da resposta SERPRO
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
```

---

### Tabela 6: `s2500_worker_cache`

```python
class S2500WorkerCache(Base):
    """Cache de trabalhadores do S-2500 para uso no S-2501 
    (migrado do MongoDB s2500_worker_cache)"""
    __tablename__ = "s2500_worker_cache"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), nullable=False, index=True)
    company_id = Column(String(100), nullable=True, index=True)
    nr_proc_trab = Column(String(50), nullable=True, index=True)
    nm_trab = Column(String(200), nullable=True)
    dt_nascto = Column(String(10), nullable=True)
    nr_insc = Column(String(14), nullable=True)
    worker_data = Column(Text, nullable=True)    # JSON com dados completos
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    source = Column(String(50), nullable=True)
    
    # Constraint UNIQUE composta
    __table_args__ = (
        UniqueConstraint('cpf', 'company_id', name='uq_cpf_company'),
    )
```

---

### Tabela 7: `cpf_consultas_extras`

```python
class CPFConsultaExtra(Base):
    """Cache de consultas extras CPF (CAEPF + Simples)
    (migrado do MongoDB cpf_consultas_extras)"""
    __tablename__ = "cpf_consultas_extras"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    caepf = Column(Text, nullable=True)              # JSON
    simples_nacional = Column(Text, nullable=True)   # JSON
    consultado_em = Column(DateTime, nullable=True)
    cache_valido_ate = Column(DateTime, nullable=True)
```

---

### Tabela 8: `esocial_events` (Scheduler S-2500)

```python
class EsocialEvent(Base):
    """Eventos S-2500 enviados ao eSocial (usado pelo scheduler)
    (migrado do MongoDB esocial_events)"""
    __tablename__ = "esocial_events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(100), unique=True, nullable=True)
    draft_id = Column(String(50), nullable=True, index=True)
    cpf_trab = Column(String(11), nullable=True, index=True)
    nr_insc = Column(String(14), nullable=True, index=True)
    nr_proc_trab = Column(String(50), nullable=True, index=True)
    status = Column(String(20), nullable=True, index=True)
    protocolo = Column(String(200), nullable=True)
    nr_recibo = Column(String(200), nullable=True)
    xml_enviado = Column(Text, nullable=True)
    xml_retorno = Column(Text, nullable=True)
    ocorrencias = Column(Text, nullable=True)     # JSON array
    retorno_completo = Column(Text, nullable=True) # JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
```

---

## 5.3 Resumo das Tabelas Novas

| # | Tabela | Migra de (MongoDB) | Campos | Tipo de dados |
|---|--------|-------------------|--------|---------------|
| 1 | `s2500_drafts` | `s2500_drafts` | ~20 | formData como JSON |
| 2 | `serpro_cache_cnpj` | `serpro_cache` | 5 | data como JSON |
| 3 | `serpro_cache_cpf` | `serpro_cpf_cache` | 5 | data como JSON |
| 4 | `serpro_cache_simples` | `serpro_simples_cache` | 5 | data como JSON |
| 5 | `serpro_cache_caepf` | `serpro_caepf_cache` | 5 | data como JSON |
| 6 | `s2500_worker_cache` | `s2500_worker_cache` | 10 | worker_data JSON |
| 7 | `cpf_consultas_extras` | `cpf_consultas_extras` | 5 | caepf/simples JSON |
| 8 | `esocial_events` | `esocial_events` | 13 | XMLs e retornos |

**Total: 8 tabelas novas → SQLite passa de 42 para 50 tabelas**

---

## 5.4 Onde Colocar os Novos Modelos?

### ❓ PERGUNTA PARA VOCÊ:

**Opção A**: Adicionar tudo no `models.py` existente (que já tem 42 classes)  
**Opção B**: Criar um `models_s2500.py` separado para os novos modelos  
**Opção C**: Criar um `models_migration.py` separado  

**Minha recomendação**: Opção A — tudo no `models.py` — para manter tudo num lugar só, como já é hoje. O arquivo vai de ~800 linhas para ~950 linhas.

---

## 5.5 Banco de Dados: 1 ou 2 arquivos?

### ❓ PERGUNTA IMPORTANTE:

Você mencionou "um banco novo para s2500_drafts e um novo para serpro cache, depois juntar com o antigo".

**Opção A (Recomendada ⭐)**: Criar direto no `s2501.db` existente
- As tabelas novas são adicionadas ao banco que já existe
- Mais simples, menos risco
- SQLAlchemy cria automaticamente com `Base.metadata.create_all(engine)`

**Opção B**: Criar um `s2500.db` separado e depois fazer merge
- Mais complexo (2 engines SQLAlchemy, 2 databases)
- Merge depois é trabalhoso (copiar tabelas entre DBs)
- Mais risco de erro

**Opção C**: Seu plano original — criar `s2500.db` temporário → migrar dados → depois jogar no `s2501.db`
- Serve como "dry run" seguro
- Requer passo extra de merge
- Mas garante que não interfere no banco original durante testes

**O que você prefere?**

---

---

---

# 6. FASE 2: MIGRAR DADOS MONGODB → SQLITE

## 6.1 Script de Migração

Vamos criar um script **`migrate_mongo_to_sqlite.py`** que:

```
1. Conecta ao MongoDB local (mongodb://localhost:27017)
2. Conecta ao SQLite (s2501.db ou novo db)
3. Para cada collection MongoDB:
   a. Lê TODOS os documentos
   b. Converte ObjectId para string
   c. Converte ISODate para datetime
   d. Serializa subdocumentos como JSON string
   e. Insere no modelo SQLAlchemy correspondente
4. Valida contagem (MongoDB count == SQLite count)
5. Relata resultado
```

## 6.2 Mapeamento de Tipos

| Tipo MongoDB | Tipo SQLite | Conversão |
|-------------|-------------|-----------|
| `ObjectId` | `String(50)` | `str(obj_id)` |
| `ISODate` | `DateTime` | Direto (Python datetime) |
| `Object/Dict` | `Text (JSON)` | `json.dumps(obj)` |
| `Array` | `Text (JSON)` | `json.dumps(arr)` |
| `String` | `String(N)` | Direto |
| `Number` | `Float/Integer` | Direto |
| `Boolean` | `Boolean` | Direto |
| `null` | `None` | Direto |

## 6.3 Tratamento Especial: `_id` do MongoDB

O `_id` do MongoDB é um `ObjectId` de 24 caracteres hexadecimais (ex: `"679e3a85c7f12b3e4a5d6789"`).

No código atual, os endpoints usam `str(draft["_id"])` para converter para string.
Na migração, vamos guardar esse ID na coluna `mongo_id` para manter compatibilidade.

### ❓ PERGUNTA: IDs

Existem referências externas a esses IDs do MongoDB? Por exemplo:
- XMLs já gerados que referenciam o `_id` do draft?
- Protocolos do eSocial vinculados ao `_id`?
- Frontend salva `draft_id` (que é o ObjectId)?

**Se SIM**: Temos que manter o `mongo_id` como campo buscável
**Se NÃO**: Podemos usar os novos IDs Integer do SQLite

**Na migração, o frontend envia `draft_id` como parâmetro de URL (`/api/s2500/draft/{draft_id}`). Isso PRECISA de atenção especial.**

Hoje o `draft_id` é o ObjectId MongoDB. Depois da migração será um Integer.
O frontend vai precisar de ajuste para usar os novos IDs.

---

## 6.4 Tratamento Especial: TTL (Time To Live)

No MongoDB, TTL indexes expiram documentos automaticamente.
No SQLite **não existe TTL**. Duas opções:

**Opção A**: Criar task periódica (APScheduler) que limpa registros expirados
```python
# A cada 1 hora, limpar caches expirados
def cleanup_expired_caches():
    db = SessionLocal()
    try:
        # Limpar worker cache expirado
        db.query(S2500WorkerCache).filter(
            S2500WorkerCache.expires_at < datetime.utcnow()
        ).delete()
        
        # Limpar serpro cache > 90 dias
        limit = datetime.utcnow() - timedelta(days=90)
        db.query(SerproCacheCNPJ).filter(SerproCacheCNPJ.cached_at < limit).delete()
        db.query(SerproCacheCPF).filter(SerproCacheCPF.cached_at < limit).delete()
        db.query(SerproCacheSimples).filter(SerproCacheSimples.cached_at < limit).delete()
        db.query(SerproCacheCAEPF).filter(SerproCacheCAEPF.cached_at < limit).delete()
        
        # Limpar consultas extras > 30 dias
        limit_30 = datetime.utcnow() - timedelta(days=30)
        db.query(CPFConsultaExtra).filter(
            CPFConsultaExtra.cache_valido_ate < datetime.utcnow()
        ).delete()
        
        db.commit()
    finally:
        db.close()
```

**Opção B**: Verificar expiração na hora da leitura (como já faz o `caepf_simples_service.py`)
```python
# Ao buscar cache, verificar se expirou
cache = db.query(SerproCacheCNPJ).filter_by(cnpj=cnpj).first()
if cache and cache.cached_at + timedelta(days=90) > datetime.utcnow():
    return json.loads(cache.data)  # Cache válido
else:
    # Cache expirado ou inexistente → consultar API
    pass
```

**Minha recomendação**: Opção B (verificar na leitura) + Opção A (cleanup periódico com scheduler).

---

## 6.5 Dados Existentes no MongoDB

### ❓ PERGUNTA:

**Você tem dados importantes no MongoDB que PRECISAM ser migrados?**

- Quantos drafts S-2500 existem?
- Existem XMLs já enviados ao eSocial via MongoDB?
- O cache SERPRO tem dados que valem a pena migrar?
- Ou podemos começar com banco limpo?

**Se tiver poucos dados**: Pode ser mais fácil começar limpo e re-criar
**Se tiver dados de produção**: O script de migração é obrigatório

---

---

---

# 7. FASE 3: ALTERAR CÓDIGO PYTHON

## 7.1 Visão Geral das Mudanças

Esta é a fase mais trabalhosa. Precisamos:

1. **Substituir** todas as chamadas `mongo_db.collection.find()` por `db.query(Model).filter()`
2. **Remover** imports de `mongodb_config`, `mongodb_safe`, `motor`, `pymongo`
3. **Remover** bloco de auto-start do MongoDB
4. **Atualizar** startup/shutdown do FastAPI (remover MongoDB)
5. **Atualizar** endpoint `/status` (remover info MongoDB)
6. **Converter** scheduler_s2500.py de PyMongo para SQLAlchemy

## 7.2 Padrão de Conversão

### ANTES (MongoDB com PyMongo):
```python
@app.get("/api/s2500/drafts")
def get_s2500_drafts(current_user = Depends(get_current_user)):
    from mongodb_config import get_sync_db
    mongo_db = get_sync_db()
    if mongo_db is None:
        raise HTTPException(status_code=500, detail="MongoDB não disponível")
    
    collection = mongo_db.s2500_drafts
    drafts = list(collection.find({"username": current_user.username})
                           .sort("createdAt", -1))
    
    for draft in drafts:
        draft["_id"] = str(draft["_id"])  # ObjectId → string
    
    return {"drafts": drafts, "total": len(drafts)}
```

### DEPOIS (SQLite com SQLAlchemy):
```python
@app.get("/api/s2500/drafts")
def get_s2500_drafts(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    drafts = db.query(S2500Draft)\
        .filter(S2500Draft.username == current_user.username)\
        .order_by(S2500Draft.created_at.desc())\
        .all()
    
    result = []
    for draft in drafts:
        draft_dict = {
            "_id": str(draft.id),  # Integer → string (mantém compatibilidade)
            "formData": json.loads(draft.form_data) if draft.form_data else {},
            "status": draft.status,
            "xmlGerado": draft.xml_gerado,
            "xmlAssinado": draft.xml_assinado,
            "xmlRetorno": draft.xml_retorno,
            "nrRecibo": draft.nr_recibo,
            "protocolo": draft.protocolo,
            "createdAt": draft.created_at.isoformat() if draft.created_at else None,
            "updatedAt": draft.updated_at.isoformat() if draft.updated_at else None,
            "username": draft.username,
            "cpfTrab": draft.cpf_trab,
            "nmTrab": draft.nm_trab,
            "nrProcTrab": draft.nr_proc_trab,
            "nrInsc": draft.nr_insc,
            "ocorrencias": json.loads(draft.ocorrencias) if draft.ocorrencias else [],
            "retorno_completo": json.loads(draft.retorno_completo) if draft.retorno_completo else None
        }
        result.append(draft_dict)
    
    return {"drafts": result, "total": len(result)}
```

### Padrão Geral de Conversão:

| Operação MongoDB | Operação SQLAlchemy |
|-----------------|---------------------|
| `collection.find(query)` | `db.query(Model).filter(...)` |
| `collection.find_one(query)` | `db.query(Model).filter(...).first()` |
| `collection.insert_one(doc)` | `db.add(Model(**data)); db.commit()` |
| `collection.update_one(query, update)` | `db.query(Model).filter(...).update(data)` |
| `collection.delete_one(query)` | `db.query(Model).filter(...).delete()` |
| `collection.count_documents(query)` | `db.query(Model).filter(...).count()` |
| `.sort("field", -1)` | `.order_by(Model.field.desc())` |
| `.limit(N)` | `.limit(N)` |
| `ObjectId(draft_id)` | `int(draft_id)` |

---

---

---

# 8. MAPEAMENTO ENDPOINT POR ENDPOINT

## 8.1 Endpoints que USAM MongoDB (Precisam Migrar)

### 📌 GRUPO A: Drafts S-2500 (10 endpoints)

| # | Método | Endpoint | Linha main.py | O que faz | MongoDB Collection |
|---|--------|----------|---------------|-----------|-------------------|
| 1 | GET | `/api/s2500/drafts` | ~2785 | Lista drafts do usuário | `s2500_drafts` |
| 2 | POST | `/api/s2500/draft` | ~2833 | Salva rascunho S-2500 | `s2500_drafts` + `s2500_worker_cache` |
| 3 | GET | `/api/s2500/draft/{draft_id}` | ~2994 | Busca draft por ID | `s2500_drafts` |
| 4 | DELETE | `/api/s2500/draft/{draft_id}` | ~3032 | Remove draft | `s2500_drafts` |
| 5 | POST | `/api/s2500/reset-status/{draft_id}` | ~3077 | Reseta status do draft | `s2500_drafts` |
| 6 | POST | `/api/s2500/generate/{draft_id}` | ~3151 | Gera XML S-2500 | `s2500_drafts` |
| 7 | POST | `/api/s2500/sign/{draft_id}` | ~3237 | Assina XML S-2500 | `s2500_drafts` |
| 8 | POST | `/api/s2500/send/{draft_id}` | ~3543 | Envia S-2500 ao eSocial | `s2500_drafts` |
| 9 | GET | `/api/s2500/consultar/{draft_id}` | ~3897 | Consulta retorno eSocial | `s2500_drafts` |
| 10 | POST | `/api/s2500/baixar-retorno/{draft_id}` | ~4059 | Baixa retorno do eSocial | `s2500_drafts` |

**Todos usam `mongo_db.s2500_drafts`**
**Todos fazem `from mongodb_config import get_sync_db`**
**Todos verificam `if mongo_db is None: raise HTTPException`**

---

### 📌 GRUPO B: Cache S-2500 Worker (3 endpoints)

| # | Método | Endpoint | Linha main.py | O que faz | MongoDB Collection |
|---|--------|----------|---------------|-----------|-------------------|
| 11 | GET | `/api/s2500/cache/{cpf}` | ~4310 | Busca worker cache | `s2500_worker_cache` |
| 12 | GET | `/api/s2500/cache` | ~4393 | Lista todos workers cache | `s2500_worker_cache` |
| 13 | DELETE | `/api/s2500/cache/{cpf}` | ~4444 | Remove worker cache | `s2500_worker_cache` |

---

### 📌 GRUPO C: Cache SERPRO (4 endpoints)

| # | Método | Endpoint | Linha main.py | O que faz | MongoDB Collections |
|---|--------|----------|---------------|-----------|-------------------|
| 14 | GET | `/api/serpro/cpf/{cpf}` | ~4483 | Consulta CPF SERPRO | `serpro_cpf_cache` |
| 15 | GET | `/api/serpro/cnpj/{cnpj}` | ~4555 | Consulta CNPJ SERPRO | `serpro_cache` |
| 16 | GET | `/api/serpro/simples/{cnpj}` | ~4654 | Consulta Simples Nacional | `serpro_simples_cache` |
| 17 | GET | `/api/serpro/caepf/{cpf}` | ~4802 | Consulta CAEPF | `serpro_caepf_cache` |

**Padrão**: Tenta cache → se não tem → consulta API SERPRO → salva cache

---

### 📌 GRUPO D: Router Consulta Extra (5 endpoints no router)

| # | Método | Endpoint | Arquivo | O que faz | MongoDB Collection |
|---|--------|----------|---------|-----------|-------------------|
| 18 | GET | `/api/consulta-extra/{cpf}` | routes/consulta_extra.py | Consulta CAEPF+Simples | `cpf_consultas_extras` |
| 19 | GET | `/api/consulta-extra/{cpf}/caepf` | routes/consulta_extra.py | Apenas CAEPF | `cpf_consultas_extras` |
| 20 | GET | `/api/consulta-extra/{cpf}/simples` | routes/consulta_extra.py | Apenas Simples | `cpf_consultas_extras` |
| 21 | DELETE | `/api/consulta-extra/{cpf}/cache` | routes/consulta_extra.py | Limpa cache | `cpf_consultas_extras` |
| 22 | GET | `/api/consulta-extra/util/cpf-to-cnpj/{cpf}` | routes/consulta_extra.py | CPF→CNPJ MEI | Nenhum (cálculo) |

---

### 📌 GRUPO E: Uso Indireto de MongoDB

| # | Endpoint/Função | Linha | O que faz | Collection |
|---|-----------------|-------|-----------|-----------|
| 23 | `GET /status` | ~148 | Verifica se MongoDB está online | Nenhuma (ping) |
| 24 | Bloco de Simples Nacional | ~695 | Cache Simples durante save empresa | `serpro_simples_cache` |
| 25 | `POST /api/s2500/draft` (worker cache) | ~2931 | Salva cache do worker | `s2500_worker_cache` |
| 26 | `POST /api/s2500/send` (error handling) | ~3507 | Salva erro no draft | `s2500_drafts` |

---

### 📌 GRUPO F: Scheduler S-2500 (arquivo separado)

| # | Arquivo | O que faz | Collection |
|---|---------|-----------|-----------|
| 27 | `scheduler_s2500.py` | Verifica retornos pendentes | `esocial_events` |

---

## 8.2 Endpoints que NÃO USAM MongoDB (Não precisam mudar)

Todos os outros 75+ endpoints que usam SQLite diretamente **NÃO precisam de nenhuma alteração**.

| Grupo | Endpoints | Banco |
|-------|-----------|-------|
| Autenticação | `/token`, `/register`, `/users/*` | SQLite |
| Tabelas de Apoio | `/tabcrprev/`, `/tipodepen/`, `/api/fae/` | SQLite |
| Trabalhadores S-2501 | `/evtcontproc/`, `/workers/`, `/calculate*` | SQLite |
| Empresas | `/api/companies/*` | SQLite |
| Funcionários | `/api/employees/*` | SQLite |
| XML eSocial | `/api/esocial/s2501/*`, `/api/esocial/s3500/*`, `/api/esocial/s2555/*` | SQLite |
| Assinatura/Envio | `/api/esocial/assinar/*`, `/api/esocial/enviar/*` | SQLite |
| Download/Preview | `/api/esocial/download/*`, `/api/esocial/preview/*` | SQLite |
| Retorno S-5501 | `/api/esocial/s5501/*` | SQLite |
| Scheduler S-5501 | `/api/esocial/s5501/scheduler/*` | SQLite |
| Repositório WebService | `/repos-webservice/*` | SQLite |
| Certificado | `/api/certificado/*` | SQLite |
| Processos | `/api/processes/*` | SQLite |
| Parcelamento | `/api/parcelamento/*` | SQLite |
| Logs | `/user-logs/*` | SQLite |
| Tabelas CNAE/FPAS | `/tabelas/cnae/*`, `/tabelas/fpas/*` | SQLite |
| Overview | `/api/company/{id}/overview` | SQLite |
| Config | `/api/config/ambiente` | SQLite |
| Cache stats | `/api/cache/*` | Memória |

---

---

---

# 9. ARQUIVOS QUE PRECISAM MUDAR

## 9.1 Arquivos a MODIFICAR

| # | Arquivo | Tamanho | O que mudar |
|---|---------|---------|-------------|
| 1 | `python-backend/main.py` | 7.481 linhas | Remover MongoDB, converter ~27 pontos de uso |
| 2 | `python-backend/models.py` | ~800 linhas | Adicionar 8 classes novas (~150 linhas) |
| 3 | `python-backend/database.py` | ~25 linhas | ⚠️ Podem não precisar mudar se manter `s2501.db` |
| 4 | `python-backend/scheduler_s2500.py` | ~350 linhas | Converter PyMongo → SQLAlchemy |
| 5 | `python-backend/services/caepf_simples_service.py` | ~420 linhas | Converter Motor async → SQLAlchemy |
| 6 | `python-backend/routes/consulta_extra.py` | ~170 linhas | Converter Motor async → SQLAlchemy |
| 7 | `python-backend/services/serpro_service.py` | ~510 linhas | Remover `SerproCacheService` MongoDB |

---

## 9.2 Mudanças Detalhadas no `main.py`

### Remover: Bloco de Auto-Start MongoDB (linhas 38-137)
```python
# REMOVER TUDO:
# AUTO-START MONGODB (SEM DOCKER)
def start_mongodb():
    """Inicia MongoDB automaticamente se não estiver rodando"""
    # ... ~100 linhas de código para iniciar mongod.exe ...
```

### Remover: Import MongoDB no startup (linha 178-179)
```python
# REMOVER:
from mongodb_config import startup_mongodb, shutdown_mongodb, ensure_indexes
```

### Modificar: Startup event (linhas 183-199)
```python
# ANTES:
async def startup():
    mongo_ok = await startup_mongodb()
    if mongo_ok:
        logger.info("Sistema híbrido: MongoDB + SQLite")
    
# DEPOIS:
async def startup():
    logger.info("🚀 Sistema iniciado (SQLite Only)")
```

### Modificar: Shutdown event (linhas 203-210)
```python
# ANTES:
async def shutdown():
    from mongodb_config import shutdown_mongodb
    await shutdown_mongodb()

# DEPOIS:
async def shutdown():
    logger.info("🛑 Sistema encerrado")
```

### Modificar: `/status` endpoint (linhas 148-165)
```python
# ANTES:
async def get_system_status():
    from mongodb_safe import is_mongodb_available
    mongo_status = await is_mongodb_available()
    return {
        "databases": {"mongodb": {...}},
        "mode": "hybrid" if mongo_status else "sqlite-only"
    }

# DEPOIS:
async def get_system_status():
    return {
        "status": "online",
        "databases": {"sqlite": {"status": "active", "file": "s2501.db"}},
        "mode": "sqlite-only",
        "features": {"s2500": True, "s2501": True}
    }
```

### Modificar: 4 Endpoints SERPRO Cache (~linhas 4483-4872)
Cada um segue o padrão:
```python
# ANTES:
mongo_db = get_sync_db()
if mongo_db is not None:
    cache_collection = mongo_db.serpro_cpf_cache
    cached = cache_collection.find_one({"cpf": cpf_clean})
    ...
    cache_collection.update_one({"cpf": cpf_clean}, {"$set": {...}}, upsert=True)

# DEPOIS:
cache = db.query(SerproCacheCPF).filter_by(cpf=cpf_clean).first()
if cache and (datetime.utcnow() - cache.cached_at).days < 90:
    return json.loads(cache.data)
...
# Salvar no cache
existing = db.query(SerproCacheCPF).filter_by(cpf=cpf_clean).first()
if existing:
    existing.data = json.dumps(serpro_data)
    existing.cached_at = datetime.utcnow()
else:
    db.add(SerproCacheCPF(cpf=cpf_clean, data=json.dumps(serpro_data), ...))
db.commit()
```

### Modificar: 10 Endpoints S-2500 Drafts (~linhas 2785-4135)
- Remover `from mongodb_config import get_sync_db`
- Remover `mongo_db = get_sync_db()` / `if mongo_db is None`
- Substituir `mongo_db.s2500_drafts.find()` por `db.query(S2500Draft)`
- Substituir `ObjectId(draft_id)` por `int(draft_id)`
- Converter leitura/escrita de `_id` 

### Modificar: 3 Endpoints S-2500 Cache (~linhas 4310-4458)
- Substituir `mongo_db[Collections.S2500_WORKER_CACHE]` por `db.query(S2500WorkerCache)`

---

## 9.3 Mudanças no `scheduler_s2500.py`

```python
# ANTES:
from mongodb_config import get_database
db = get_database()  # MongoDB sync
collection = db['esocial_events']
pendentes = list(collection.find({"status": "pending_response"}))
collection.update_one({"_id": draft_id}, {"$set": {"status": "processed"}})

# DEPOIS:
from database import SessionLocal
from models import EsocialEvent
db = SessionLocal()
pendentes = db.query(EsocialEvent).filter(EsocialEvent.status == "pending_response").all()
event = db.query(EsocialEvent).filter_by(draft_id=str(draft_id)).first()
event.status = "processed"
db.commit()
db.close()
```

---

## 9.4 Mudanças no `services/caepf_simples_service.py`

Este arquivo usa **Motor (async MongoDB)**. Precisa converter para SQLAlchemy.

```python
# ANTES:
class CAEPFSimplesService:
    COLLECTION_NAME = "cpf_consultas_extras"
    
    def __init__(self, db, environment="production"):
        self.collection = db[self.COLLECTION_NAME]  # MongoDB collection
    
    async def _buscar_cache(self, cpf):
        return await self.collection.find_one({"cpf": cpf})
    
    async def _salvar_cache(self, cpf, dados):
        await self.collection.update_one(
            {"cpf": cpf}, {"$set": dados}, upsert=True
        )

# DEPOIS:
class CAEPFSimplesService:
    def __init__(self, db_session, environment="production"):
        self.db = db_session  # SQLAlchemy Session
    
    def buscar_cache(self, cpf):
        return self.db.query(CPFConsultaExtra).filter_by(cpf=cpf).first()
    
    def salvar_cache(self, cpf, dados):
        existing = self.db.query(CPFConsultaExtra).filter_by(cpf=cpf).first()
        if existing:
            existing.caepf = json.dumps(dados.get("caepf"))
            existing.simples_nacional = json.dumps(dados.get("simples_nacional"))
            existing.consultado_em = dados.get("consultado_em")
            existing.cache_valido_ate = dados.get("cache_valido_ate")
        else:
            self.db.add(CPFConsultaExtra(cpf=cpf, ...))
        self.db.commit()
```

**⚠️ ATENÇÃO**: Este service era **async** (Motor é async). Com SQLAlchemy a versão padrão é **sync**.
- Se os endpoints de `consulta_extra.py` são async → precisam de `run_in_threadpool`
- Ou converter os endpoints para sync

---

## 9.5 Mudanças no `routes/consulta_extra.py`

```python
# ANTES:
from mongodb_config import get_async_db

@router.get("/{cpf}")
async def consultar_cpf_extras(cpf: str):
    db = await get_async_db()
    service = CAEPFSimplesService(db)
    resultado = await service.consultar_cpf_completo(cpf=cpf)
    return resultado

# DEPOIS:
from database import SessionLocal

@router.get("/{cpf}")
def consultar_cpf_extras(cpf: str, db: Session = Depends(get_db)):
    service = CAEPFSimplesService(db)
    resultado = service.consultar_cpf_completo(cpf=cpf)
    return resultado
```

---

---

---

# 10. ARQUIVOS QUE SERÃO REMOVIDOS

Após a migração, estes arquivos não são mais necessários:

| # | Arquivo | Motivo |
|---|---------|--------|
| 1 | `python-backend/mongodb_config.py` | Toda configuração MongoDB |
| 2 | `python-backend/mongodb_safe.py` | Wrapper MongoDB com proteção |
| 3 | `python-backend/create_admin_user_mongodb.py` | Script de admin para MongoDB |
| 4 | `python-backend/services/serpro_service.py` → Classe `SerproCacheService` | Apenas a classe de cache |
| 5 | `serpro_service_s2500.py` (raiz) | Se existir, é MongoDB |

**NÃO REMOVER** (continuam necessários):
- `services/serpro_service.py` → Classes `SerpoCNPJService`, `SerpoCPFService`, `SerproSimplesCAEPFService` (chamam API SERPRO, não MongoDB)
- `scheduler_s2500.py` → Continua existindo mas convertido para SQLAlchemy
- `routes/consulta_extra.py` → Continua existindo mas convertido

---

---

---

# 11. RISCOS E DECISÕES

## 11.1 Riscos Identificados

### 🔴 RISCO ALTO: Compatibilidade de IDs

**Problema**: O frontend usa `draft_id` como ObjectId MongoDB (string hex de 24 chars).
Após migração, o ID será Integer.

**Impacto**: 
- URLs como `/api/s2500/draft/679e3a85c7f12b3e4a5d6789` → `/api/s2500/draft/1`
- Frontend precisa aceitar Integer como ID
- Links e referências nos XMLs podem ter IDs antigos

**Mitigação**:
- Manter coluna `mongo_id` para referência cruzada
- No endpoint, aceitar tanto Integer quanto mongo_id:
```python
def get_s2500_draft(draft_id: str):
    # Tentar como Integer primeiro
    try:
        draft = db.query(S2500Draft).filter_by(id=int(draft_id)).first()
    except ValueError:
        # Se não é Integer, tentar como mongo_id
        draft = db.query(S2500Draft).filter_by(mongo_id=draft_id).first()
```

---

### 🟡 RISCO MÉDIO: Tamanho do `formData` JSON

**Problema**: SQLite Text pode ficar lento com JSONs muito grandes
**Impacto**: Drafts com muitos contratos/trabalhadores podem ter JSON de 50KB+
**Mitigação**: SQLite lida bem com Text de até 1GB. Para o volume do sistema, não é problema.

---

### 🟡 RISCO MÉDIO: Async → Sync

**Problema**: `caepf_simples_service.py` e `consulta_extra.py` usam Motor (async). SQLAlchemy padrão é sync.
**Impacto**: Chamadas bloqueantes durante queries SQL
**Mitigação**: 
- SQLite é local (< 1ms por query), bloqueio é desprezível
- Alternativamente, usar `databases` lib ou `sqlalchemy[asyncio]`
- **Recomendação**: Converter para sync (mais simples), pois SQLite é rápido

---

### 🟢 RISCO BAIXO: Performance do Cache

**Problema**: MongoDB tem índices mais flexíveis que SQLite
**Impacto**: Queries de cache podem ser microsegundos mais lentas
**Mitigação**: Com índices corretos no SQLite, a diferença é desprezível

---

### 🟢 RISCO BAIXO: Teste de Regressão

**Problema**: Muitos endpoints mudam
**Impacto**: Possíveis bugs durante migração
**Mitigação**: 
- Testar endpoint por endpoint
- Manter branch de backup
- Dados de teste disponíveis em `e2e-tests/DADOS_TESTE.md`

---

## 11.2 Decisões Necessárias

| # | Decisão | Opções | Minha Recomendação |
|---|---------|--------|-------------------|
| D1 | Como guardar formData | JSON Text vs Tabelas | **JSON Text** |
| D2 | Onde adicionar modelos | models.py vs models_s2500.py | **models.py** |
| D3 | Banco: 1 ou 2 arquivos | s2501.db vs s2500.db separado | **s2501.db (direto)** |
| D4 | TTL dos caches | Cleanup periódico vs Na leitura | **Ambos** |
| D5 | IDs dos drafts | Integer novo vs Manter mongo_id | **Integer + mongo_id backup** |
| D6 | Async vs Sync | Manter async vs Converter sync | **Converter sync** |
| D7 | Migrar dados existentes | Sim vs Começar limpo | **Depende da resposta** |
| D8 | Branch de trabalho | Nova branch vs Na main | **Nova branch** |

---

---

---

# 12. PERGUNTAS PARA VOCÊ DECIDIR

Antes de começar a implementar, preciso das suas respostas:

---

### ❓ PERGUNTA 1: Dados Existentes
**Você tem dados no MongoDB que PRECISA manter?**
- [] Sim, tenho drafts S-2500 importantes que não posso perder
- [ ] Sim, tenho cache SERPRO que vale a pena migrar
- [x] Não, posso começar com banco limpo (mais simples)
- [ ] Não tenho certeza, preciso verificar
  
**Se "sim"**: Criaremos script de migração
**Se "não"**: Pulamos a FASE 2 e apenas criamos as tabelas vazias

---

### ❓ PERGUNTA 2: Banco de Dados
**Onde criar as tabelas novas?**
- [x ] Direto no `s2501.db` (mais simples, recomendado)
- [ ] Num `s2500.db` separado primeiro, depois juntar
- [ ] Num `s2500.db` separado e manter separado (2 databases SQLite)

---

### ❓ PERGUNTA 3: FormData
**Como guardar o formData do S-2500?**
- [x ] Como JSON Text numa coluna (recomendado)
- [ ] Em tabelas relacionais normalizadas (mais trabalho)

---

### ❓ PERGUNTA 4: Branch
**Em qual branch trabalhar?**
- [ x] Criar nova branch `feature/mongodb-to-sqlite` a partir da `main` (recomendado)
- [ ] Trabalhar direto na `main`
- [ ] Outra: ___________

---

### ❓ PERGUNTA 5: Renomear Banco?
**Quer renomear o banco de `s2501.db` para algo mais genérico?**
- [ x] Manter `s2501.db` (não muda nada no código existente)
- [ ] Renomear para `esocial.db` ou `sistema.db` (requer mudar config)
- [ ] Não importa

---

### ❓ PERGUNTA 6: Scheduler
**O scheduler_s2500.py usa `esocial_events` collection. Ele é importante?**
- [ x] Sim, precisa funcionar 100% — migrar `esocial_events` para SQLite
- [ ] Não é crítico, pode ser simplificado
- [ ] Não sei o que faz, preciso de explicação

**Explicação**: O scheduler roda periodicamente (a cada X minutos) e verifica se há S-2500 enviados ao eSocial com status "pending_response". Para cada um, ele consulta o WebService para ver se já foi processado e atualiza o status. É ele que faz o sistema saber automaticamente quando o eSocial processou um evento sem o usuário precisar clicar em "Consultar".

---

### ❓ PERGUNTA 7: Ordem de Execução
**Prefere que eu faça tudo de uma vez ou em etapas com validação?**
- [ ] Tudo de uma vez num PR grande (mais rápido, mais risco)
- [x ] Etapa por etapa com teste entre cada uma (mais seguro, mais lento)

---

### ❓ PERGUNTA 8: Frontend
**O frontend precisa de mudança?**

Baseado na análise, o frontend envia e recebe `draft_id` como string.
- Se mantivermos `str(draft.id)` na resposta, o frontend NÃO precisa mudar
- SE o frontend comparar IDs ou formatar IDs, pode precisar de ajuste

- [x ] verificar o frontend
- [ ] Não se preocupe com frontend agora, faz só backend

---

---

---

# 13. CHECKLIST DE EXECUÇÃO

## Fase 1: Preparação
- [ ] 1.1 Criar branch `feature/mongodb-to-sqlite` a partir da `main`
- [ ] 1.2 Fazer backup do `s2501.db` atual
- [ ] 1.3 Fazer dump do MongoDB (se tiver dados)
- [ ] 1.4 Adicionar 8 classes novas no `models.py`
- [ ] 1.5 Rodar `Base.metadata.create_all(engine)` para criar tabelas
- [ ] 1.6 Verificar que tabelas foram criadas com `sqlite3 s2501.db ".tables"`

## Fase 2: Migração de Dados (se necessário)
- [ ] 2.1 Criar script `migrate_mongo_to_sqlite.py`
- [ ] 2.2 Rodar migração de `s2500_drafts`
- [ ] 2.3 Rodar migração de `serpro_cache` (4 collections)
- [ ] 2.4 Rodar migração de `s2500_worker_cache`
- [ ] 2.5 Rodar migração de `cpf_consultas_extras`
- [ ] 2.6 Rodar migração de `esocial_events`
- [ ] 2.7 Validar contagens MongoDB vs SQLite
- [ ] 2.8 Validar integridade (spot check de 5 registros)

## Fase 3: Código - Startup/Shutdown
- [ ] 3.1 Remover bloco auto-start MongoDB (linhas 38-137)
- [ ] 3.2 Remover import `mongodb_config` no startup
- [ ] 3.3 Simplificar `startup_event()` e `shutdown_event()`
- [ ] 3.4 Atualizar endpoint `/status`
- [ ] 3.5 Testar: backend inicia sem MongoDB

## Fase 3: Código - Endpoints S-2500 Drafts
- [ ] 3.6 Converter `GET /api/s2500/drafts`
- [ ] 3.7 Converter `POST /api/s2500/draft`
- [ ] 3.8 Converter `GET /api/s2500/draft/{id}`
- [ ] 3.9 Converter `DELETE /api/s2500/draft/{id}`
- [ ] 3.10 Converter `POST /api/s2500/reset-status/{id}`
- [ ] 3.11 Converter `POST /api/s2500/generate/{id}`
- [ ] 3.12 Converter `POST /api/s2500/sign/{id}`
- [ ] 3.13 Converter `POST /api/s2500/send/{id}`
- [ ] 3.14 Converter `GET /api/s2500/consultar/{id}`
- [ ] 3.15 Converter `POST /api/s2500/baixar-retorno/{id}`
- [ ] 3.16 Testar: Criar draft → gerar XML → assinar → enviar (fluxo completo)

## Fase 3: Código - Endpoints Cache
- [ ] 3.17 Converter `GET /api/s2500/cache/{cpf}`
- [ ] 3.18 Converter `GET /api/s2500/cache`
- [ ] 3.19 Converter `DELETE /api/s2500/cache/{cpf}`
- [ ] 3.20 Testar: Cache de workers funciona

## Fase 3: Código - Endpoints SERPRO
- [ ] 3.21 Converter `GET /api/serpro/cpf/{cpf}`
- [ ] 3.22 Converter `GET /api/serpro/cnpj/{cnpj}`
- [ ] 3.23 Converter `GET /api/serpro/simples/{cnpj}`
- [ ] 3.24 Converter `GET /api/serpro/caepf/{cpf}`
- [ ] 3.25 Testar: Consulta SERPRO com cache funciona

## Fase 3: Código - Bloco Simples no Save Company
- [ ] 3.26 Converter cache Simples Nacional no bloco de empresas (~linha 695)

## Fase 3: Código - Consulta Extra
- [ ] 3.27 Converter `services/caepf_simples_service.py` (async → sync)
- [ ] 3.28 Converter `routes/consulta_extra.py` (async → sync)
- [ ] 3.29 Testar: `/api/consulta-extra/{cpf}` funciona

## Fase 3: Código - Scheduler
- [ ] 3.30 Converter `scheduler_s2500.py` (PyMongo → SQLAlchemy)
- [ ] 3.31 Testar: Scheduler roda e verifica retornos pendentes

## Fase 3: Código - Limpeza
- [ ] 3.32 Remover `mongodb_config.py`
- [ ] 3.33 Remover `mongodb_safe.py`
- [ ] 3.34 Remover `create_admin_user_mongodb.py`
- [ ] 3.35 Remover classe `SerproCacheService` do `serpro_service.py`
- [ ] 3.36 Remover imports de `motor`, `pymongo` do código
- [ ] 3.37 Remover `motor` e `pymongo` do `requirements.txt` (se tiver)
- [ ] 3.38 Atualizar requirements.txt

## Fase 4: Validação Final
- [ ] 4.1 Testar TODOS os 98 endpoints (smoke test)
- [ ] 4.2 Teste E2E: Wizard S-2500 completo (8 steps)
- [ ] 4.3 Teste E2E: Fluxo S-2501 completo
- [ ] 4.4 Teste: SERPRO consultas com cache
- [ ] 4.5 Teste: Login, criação de usuário
- [ ] 4.6 Verificar que MongoDB NÃO é mais necessário
- [ ] 4.7 Desligar MongoDB e confirmar que sistema roda 100%
- [ ] 4.8 Commit/Push na branch

---

---

---

# 14. ESTIMATIVA DE TRABALHO

## Tempo Estimado por Fase

| Fase | Descrição | Linhas de código | Tempo estimado |
|------|-----------|-----------------|----------------|
| Fase 1 | Criar tabelas (modelos SQLAlchemy) | ~150 linhas novas | 30 min |
| Fase 2 | Script migração dados | ~200 linhas | 1-2 horas |
| Fase 3.1 | Startup/Shutdown/Status | ~100 linhas mudadas | 30 min |
| Fase 3.2 | 10 Endpoints S-2500 Drafts | ~800 linhas mudadas | 3-4 horas |
| Fase 3.3 | 3 Endpoints Cache Worker | ~150 linhas mudadas | 30 min |
| Fase 3.4 | 4 Endpoints SERPRO | ~300 linhas mudadas | 1-2 horas |
| Fase 3.5 | Consulta Extra (service + route) | ~300 linhas mudadas | 1-2 horas |
| Fase 3.6 | Scheduler S-2500 | ~100 linhas mudadas | 30 min |
| Fase 3.7 | Limpeza de arquivos | Deletar 3 arquivos | 15 min |
| Fase 4 | Testes e validação | — | 2-3 horas |
| **TOTAL** | | **~2.100 linhas** | **~10-14 horas** |

## Complexidade

| Tarefa | Complexidade | Motivo |
|--------|-------------|--------|
| Modelos SQLAlchemy | 🟢 Fácil | Copiar estrutura MongoDB → colunas |
| Migração de dados | 🟡 Médio | Conversão ObjectId, JSON, datas |
| Endpoints S-2500 Drafts | 🔴 Alto | 10 endpoints grandes, XML handling |
| Endpoints SERPRO Cache | 🟢 Fácil | Padrão repetitivo |
| CAEPFSimplesService | 🟡 Médio | Async → Sync conversion |
| Scheduler | 🟡 Médio | PyMongo → SQLAlchemy |
| Testes | 🟡 Médio | Muitos endpoints, fluxo complexo |

---

---

---

# 15. PLANO DE ROLLBACK

Se algo der errado DEPOIS da migração:

## 15.1 Antes de Começar

```bash
# 1. Fazer backup do s2501.db
cp python-backend/s2501.db python-backend/s2501_BACKUP_PRE_MIGRACAO.db

# 2. Dump do MongoDB  
mongodump --db esocial_system --out backups/mongodb_pre_migracao/

# 3. Criar branch de segurança
git checkout main
git checkout -b backup/pre-sqlite-migration
git push origin backup/pre-sqlite-migration
```

## 15.2 Se Precisar Voltar

```bash
# 1. Voltar para branch main original
git checkout main

# 2. Restaurar banco se necessário
cp python-backend/s2501_BACKUP_PRE_MIGRACAO.db python-backend/s2501.db

# 3. MongoDB continua intacto (nunca modificamos MongoDB)
# 4. Sistema volta ao estado original
```

**O MongoDB NÃO será modificado durante a migração.** Apenas LEMOS dados dele.
Se a migração falhar, o sistema original continua funcionando na `main`.

---

---

---

# 📊 RESUMO VISUAL FINAL

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    MIGRAÇÃO MONGODB → SQLITE                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  📦 MONGODB (7 collections)         →    📦 SQLITE (8 tabelas novas)   │
│                                                                         │
│  s2500_drafts                       →    s2500_drafts                   │
│  serpro_cache                       →    serpro_cache_cnpj              │
│  serpro_cpf_cache                   →    serpro_cache_cpf               │
│  serpro_simples_cache               →    serpro_cache_simples           │
│  serpro_caepf_cache                 →    serpro_cache_caepf             │
│  s2500_worker_cache                 →    s2500_worker_cache             │
│  cpf_consultas_extras               →    cpf_consultas_extras           │
│  esocial_events (scheduler)         →    esocial_events                 │
│                                                                         │
│  📝 CÓDIGO (7 arquivos mudam)                                          │
│                                                                         │
│  main.py          → 27 pontos de alteração                              │
│  models.py        → +8 classes novas                                    │
│  scheduler_s2500  → PyMongo → SQLAlchemy                                │
│  caepf_service    → Motor async → SQLAlchemy sync                       │
│  consulta_extra   → Motor async → SQLAlchemy sync                       │
│  serpro_service   → Remover SerproCacheService                          │
│  database.py      → Possivelmente sem mudança                           │
│                                                                         │
│  🗑️ REMOVER (3 arquivos)                                               │
│                                                                         │
│  mongodb_config.py     ❌ Deletar                                       │
│  mongodb_safe.py       ❌ Deletar                                       │
│  create_admin_mongodb  ❌ Deletar                                       │
│                                                                         │
│  🔰 RESULTADO FINAL                                                     │
│                                                                         │
│  ANTES: MongoDB + SQLite (2 bancos, 3 drivers, MongoDB opcional)       │
│  DEPOIS: SQLite apenas (1 banco, 1 ORM, zero dependências externas)    │
│                                                                         │
│  ⏱️ Tempo estimado: 10-14 horas                                        │
│  📊 Linhas alteradas: ~2.100                                            │
│  🧪 Endpoints afetados: ~27 / 98 total                                 │
│  ✅ Endpoints intactos: ~71 / 98 total                                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## ✅ RESPOSTAS CONSOLIDADAS (respondidas em 12/02/2026)

| # | Pergunta | Resposta |
|---|----------|---------|
| P1 | Dados existentes | **Banco limpo** — não migrar dados |
| P2 | Onde criar tabelas | **Direto no s2501.db** |
| P3 | FormData | **JSON Text** |
| P4 | Branch | **feature/mongodb-to-sqlite** a partir da main |
| P5 | Renomear banco | **NÃO — manter s2501.db** |
| P6 | Scheduler | **SIM — precisa funcionar 100%** |
| P7 | Ordem | **Etapa por etapa com teste** |
| P8 | Frontend | **Verificar IDs** (ObjectId → Integer) |
| Inline: Modelos | **No models.py existente** (Opção A) |
| Inline: TTL | **Na leitura + cleanup periódico** (ambos) |
| Inline: IDs | **Integer novo + coluna mongo_id backup** |
| Inline: Async | **Converter para sync** |

## ✅ STATUS: MIGRAÇÃO CONCLUÍDA (12/02/2026)

**Branch:** `feature/mongodb-to-sqlite` | **Commit:** `c79a64e`  
**51 arquivos alterados** | 3.557 inserções | 4.170 remoções

Todas as 10 ETAPAs foram executadas com sucesso:
- ✅ ETAPA 1: Branch + Backup
- ✅ ETAPA 2: 8 novos modelos SQLAlchemy
- ✅ ETAPA 3: Startup/Status sem MongoDB
- ✅ ETAPA 4: 11 endpoints S-2500 draft
- ✅ ETAPA 5: 3 endpoints worker cache
- ✅ ETAPA 6: 4 endpoints SERPRO cache
- ✅ ETAPA 7: Cache Simples Nacional inline
- ✅ ETAPA 8: Todos os services (6 relatórios + caepf_simples + consulta_extra)
- ✅ ETAPA 9: scheduler_s2500.py
- ✅ ETAPA 10: Cleanup (23 scripts deletados, pymongo/motor removidos)

---

---

---

# 🚀 PLANO PÓS-MIGRAÇÃO (ETAPAs 11-17)

> **Data:** 12 de Fevereiro de 2026  
> **Objetivo:** Finalizar a limpeza, testar, e preparar para merge na `main`

---

## RESUMO DAS ETAPAS RESTANTES

| # | Etapa | Prioridade | Esforço | Descrição |
|---|-------|-----------|---------|-----------|
| 11 | Docker Compose | 🔴 CRÍTICO | Médio | Remover serviços MongoDB dos docker-compose |
| 12 | Env Files + Legacy | 🔴 CRÍTICO | Pequeno | Limpar .env files e decidir sobre pasta `sistema2500/` |
| 13 | Frontend | 🟡 MÉDIO | Pequeno | Renomear `saveToMongoDB`, corrigir textos no Step7 |
| 14 | Testes Backend | 🟡 MÉDIO | Pequeno | Atualizar tests_fase7.py, remover fallback MongoDB |
| 15 | Comentários Backend | 🟡 MÉDIO | Pequeno | Limpar ~15 comentários/docstrings MongoDB no main.py e models |
| 16 | Scripts PowerShell | 🟢 BAIXO | Pequeno | Deletar start-mongodb.ps1, atualizar start-local.ps1/start.ps1 |
| 17 | Merge + Teste Final | 🔴 CRÍTICO | Médio | Merge na main, rodar servidor, testar endpoints |

---

## ETAPA 11: Docker Compose (🔴 CRÍTICO)

### Problema
Ambos os `docker-compose.yml` definem serviços MongoDB e o backend depende deles.

### Ações
- [ ] `docker-compose.yml` → Remover serviço `mongodb`, remover `depends_on: mongodb`, remover env vars `MONGODB_URL`/`DATABASE_NAME`, remover volumes `mongodb_data`/`mongodb_config`
- [ ] `docker-compose.s2501.yml` → Remover serviço `mongodb-s2501`, remover `depends_on`, remover env vars MongoDB
- [ ] Adicionar volume mount para `s2501.db` no container do backend

### Arquivos
```
docker-compose.yml
docker-compose.s2501.yml
```

---

## ETAPA 12: Env Files + Legacy Code (🔴 CRÍTICO)

### Problema
Arquivos `.env` ainda contêm `MONGODB_URL` e a pasta `sistema2500/` inteira depende de MongoDB.

### Ações
- [ ] `.env.s2501` → Remover linhas `MONGODB_URL` e `MONGODB_DATABASE`
- [ ] `.env.s2500.example` → Remover variáveis MongoDB, atualizar para SQLite-only
- [ ] `sistema2500/.env` → Remover variáveis MongoDB
- [ ] `sistema2500/` → **Decisão:** deletar ou mover para `_legacy/` (pasta totalmente MongoDB, imports motor/pymongo no `database.py`)

### Arquivos
```
.env.s2501
.env.s2500.example
sistema2500/.env
sistema2500/           (pasta inteira - legacy)
```

---

## ETAPA 13: Frontend - Limpeza de Referências MongoDB (🟡 MÉDIO)

### Problema
Funções e textos visuais ainda mencionam MongoDB.

### Ações
| Arquivo | O Que Fazer |
|---------|-------------|
| `Step8XMLGeneration.js` | Renomear função `saveToMongoDB` → `saveDraft` |
| `Step7Validation.js` | Trocar comentário `// SALVAR NO MONGODB` → `// SALVAR DRAFT` |
| `Step7Validation.js` | Trocar texto UI "dados serão salvos no MongoDB" → "dados serão salvos" |
| `WizardS2500.js` | Limpar comentário "Aceitar ObjectIds do MongoDB" e console.log |
| `ReposWebServiceS2500.js` | Limpar comentários "draft MongoDB" |
| `ReposWebService.js` | Limpar comentários "coleção MongoDB" |

### Arquivos
```
frontend/src/components/wizard/Step8XMLGeneration.js
frontend/src/components/wizard/Step7Validation.js
frontend/src/components/wizard/WizardS2500.js
frontend/src/components/ReposWebServiceS2500.js
frontend/src/components/ReposWebService.js
```

---

## ETAPA 14: Testes Backend (🟡 MÉDIO)

### Problema
`tests_fase7.py` tem lógica de fallback que aceita falhas como "MongoDB não disponível" quando na verdade agora deveria funcionar 100% sem MongoDB.

### Ações
- [ ] Remover bloco de fallback MongoDB (linhas 256-258)
- [ ] Atualizar assertions para esperar sucesso direto (SQLite sempre disponível)
- [ ] Verificar se existe mais algum teste que precisa atualizar

### Arquivos
```
python-backend/tests_fase7.py
```

---

## ETAPA 15: Limpeza de Comentários Backend (🟡 MÉDIO)

### Problema
~15 comentários/docstrings no `main.py` e `models_extra/` ainda mencionam MongoDB.

### Ações no main.py
| Linha | De | Para |
|-------|-----|------|
| 143 | `MongoDB removido para evitar timeouts` | `Sistema usa apenas SQLite` |
| 175 | `MongoDB desabilitado` | Remover comentário |
| 282 | `MongoDB desabilitado para evitar timeouts` | `Sistema SQLite-only` |
| 2769 | `compatível com formato MongoDB antigo` | `compatível com formato dict` |
| 3272 | `formato MongoDB para xml_generator` | `formato dict para xml_generator` |
| 3546, 3879, 4024 | `ID do draft S-2500 no MongoDB` | `ID do draft S-2500` |
| 4449 | `cache MongoDB (síncrono)` | `cache SQLite` |
| 4548 | `cache MongoDB` | `cache SQLite` |

### Ações no models_extra/
| Arquivo | De | Para |
|---------|-----|------|
| `cpf_consulta_extra.py:82` | `DOCUMENTO COMPLETO NO MONGODB` | `DOCUMENTO COMPLETO` |
| `cpf_consulta_extra.py:86` | `Documento completo salvo no MongoDB` | `Documento completo` |

### Arquivos
```
python-backend/main.py (~10 linhas)
python-backend/models_extra/cpf_consulta_extra.py (~2 linhas)
```

---

## ETAPA 16: Scripts PowerShell (🟢 BAIXO)

### Problema
Scripts de inicialização ainda tentam iniciar MongoDB.

### Ações
- [ ] **DELETAR** `start-mongodb.ps1` (inteiramente dedicado a MongoDB)
- [ ] `start-local.ps1` → Remover Step [1/3] que tenta `Start-Service MongoDB`
- [ ] `start.ps1` → Remover linha que imprime `MongoDB: mongodb://localhost:27017`, remover dependência docker-compose MongoDB

### Arquivos
```
start-mongodb.ps1     (deletar)
start-local.ps1       (editar)
start.ps1             (editar)
```

---

## ETAPA 17: Merge na Main + Teste Final (🔴 CRÍTICO)

### Ações
- [ ] Rodar servidor `python main.py` e testar:
  - [ ] `GET /status` → deve retornar `sqlite`
  - [ ] `POST /api/s2500/draft` → criar draft
  - [ ] `GET /api/s2500/drafts` → listar drafts
  - [ ] `GET /api/s2500/draft/{id}` → buscar draft específico
  - [ ] `DELETE /api/s2500/draft/{id}` → deletar draft
  - [ ] Cache SERPRO endpoints funcional
  - [ ] Worker cache endpoints funcional
- [ ] Rodar frontend `npm run dev` e verificar wizard S-2500 funciona
- [ ] `git checkout main`
- [ ] `git merge feature/mongodb-to-sqlite`
- [ ] `git push origin main`
- [ ] Tag de release opcional: `git tag v2.0.0-sqlite-only`

---

## ORDEM DE EXECUÇÃO RECOMENDADA

```
ETAPA 15 (Comentários) ─────► Rápido, sem risco
ETAPA 14 (Testes) ──────────► Rápido, sem risco  
ETAPA 13 (Frontend) ───────► Rápido, sem risco
ETAPA 16 (Scripts PS1) ────► Rápido, sem risco
ETAPA 11 (Docker) ─────────► Médio, precisa testar
ETAPA 12 (Env + Legacy) ──► Médio, decisão sobre sistema2500/
ETAPA 17 (Merge + Teste) ─► Final, integração completa
```

---

*Documento atualizado por Copilot (Opus 4.6) — 12/02/2026*  
*Migração ETAPAs 1-10 concluída | ETAPAs 11-17 pendentes*  
*Branch: `feature/mongodb-to-sqlite` | Commit: `c79a64e`*
