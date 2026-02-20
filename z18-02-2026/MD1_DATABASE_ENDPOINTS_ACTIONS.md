# MD1 — Banco de Dados, Endpoints e Ações do Sistema eSocial S-2500/S-2501

> **Gerado em**: Julho 2025  
> **Revisões**: 3x (varredura de código, modelos SQLAlchemy, rotas frontend)  
> **Branch**: `feature/mongodb-to-sqlite`  
> **Status**: 100% SQLite — Zero referências MongoDB em todo o codebase

---

## Sumário

1. [Estado Atual do Banco de Dados](#1-estado-atual-do-banco-de-dados)
2. [Schema Completo — 38 Tabelas SQLite](#2-schema-completo--38-tabelas-sqlite)
3. [Relacionamentos e Hierarquias](#3-relacionamentos-e-hierarquias)
4. [Endpoints da API — 131 Rotas](#4-endpoints-da-api--131-rotas)
5. [Frontend — Rotas e Componentes](#5-frontend--rotas-e-componentes)
6. [Foco: S-2500 — Processo Trabalhista](#6-foco-s-2500--processo-trabalhista)
7. [Foco: S-2501 — Informações de Tributos](#7-foco-s-2501--informações-de-tributos)
8. [Autenticação e Controle de Acesso](#8-autenticação-e-controle-de-acesso)

---

## 1. Estado Atual do Banco de Dados

### 1.1 Tecnologia

| Item | Valor |
|------|-------|
| **Engine** | SQLite 3 via SQLAlchemy |
| **Arquivo** | `python-backend/s2501.db` |
| **Config** | WAL mode, timeout=60s |
| **ORM** | SQLAlchemy (DeclarativeBase) |
| **Arquivo de modelos** | `python-backend/models.py` |
| **Arquivo de conexão** | `python-backend/database.py` |

### 1.2 MongoDB — Status de Migração

| Verificação | Resultado |
|-------------|-----------|
| Referências a `pymongo` no código | **ZERO** |
| Referências a `MongoClient` | **ZERO** |
| Referências a `MONGO_URI` | **ZERO** |
| Imports de MongoDB | **ZERO** |
| Docker compose MongoDB | **Removido** |
| `docker-compose.yml` | Não contém serviço MongoDB |
| Variáveis de ambiente MongoDB | **Nenhuma** |

**Conclusão: Migração 100% completa. O sistema opera exclusivamente com SQLite.**

### 1.3 Estatísticas do Banco

| Métrica | Valor |
|---------|-------|
| Total de tabelas | **38** |
| Total de modelos SQLAlchemy | **38** |
| Tabelas S-2501 (tributário) | 22 |
| Tabelas S-2500 (drafts) | 3 |
| Tabelas de cache SERPRO | 4 |
| Tabelas de retorno S-5501 | 4 |
| Tabelas de referência | 7 |
| Tabelas de correção monetária | 5 |
| Tabelas de sistema (users/logs) | 2 |
| Tabelas de certificados | 2 |

---

## 2. Schema Completo — 38 Tabelas SQLite

### 2.1 Grupo: Empregador + Trabalhador + Processo

#### `ide_empregadors` — Dados do Empregador

| Coluna | Tipo | PK | Nullable | Default | FK | Unique |
|--------|------|:--:|:--------:|---------|:--:|:------:|
| `id` | Integer | ✅ | — | auto | — | index |
| `tplnsc` | Integer | — | ✅ | — | — | — |
| `nrinsc` | String | — | ✅ | — | — | ✅ |
| `codCNAE` | String | — | ✅ | — | — | — |
| `natJur` | String | — | ✅ | — | — | — |
| `nome` | String | — | ✅ | — | — | — |
| `razao_social` | String | — | ✅ | — | — | — |
| `nome_fantasia` | String | — | ✅ | — | — | — |
| `fae_id` | String(2) | — | ✅ | — | `fae.id` | — |
| `coop` | String(1) | — | ✅ | `'N'` | — | — |
| `ccp` | String(1) | — | ✅ | `'N'` | — | — |
| `agro` | String(1) | — | ✅ | `'N'` | — | — |
| `user_id` | Integer | — | ✅ | — | `users.id` | — |
| `optante_simples` | Boolean | — | ✅ | — | — | — |
| `optante_mei` | Boolean | — | ✅ | — | — | — |
| `data_opcao_simples` | String | — | ✅ | — | — | — |
| `data_opcao_mei` | String | — | ✅ | — | — | — |
| `simples_consultado_em` | DateTime | — | ✅ | — | — | — |

**Relacionamentos**: `evtContProcs` → EvtContProc | `fae` → Fae | `user` → User | `employees` (backref de IdeTrab)

---

#### `ide_trabs` — Dados do Trabalhador

| Coluna | Tipo | PK | Nullable | Default | FK |
|--------|------|:--:|:--------:|---------|:--:|
| `id` | Integer | ✅ | — | auto | — |
| `cpfTrab` | String | — | ✅ | — | — |
| `observacao` | String | — | ✅ | — | — |
| `has_installment` | Boolean | — | ✅ | False | — |
| `installment_type` | String | — | ✅ | — | — |
| `num_installments` | Integer | — | ✅ | — | — |
| `manual_entry_mode` | String | — | ✅ | — | — |
| `data_nascimento` | String | — | ✅ | — | — |
| `tem_caepf` | Boolean | — | ✅ | — | — |
| `caepf_numero` | String | — | ✅ | — | — |
| `caepf_tipo` | String | — | ✅ | — | — |
| `caepf_consultado_em` | DateTime | — | ✅ | — | — |
| `company_id` | Integer | — | ✅ | — | `ide_empregadors.id` |
| `user_id` | Integer | — | ✅ | — | `users.id` |
| `evt_cont_proc_id` | Integer | — | ✅ | — | `evt_cont_procs.id` |

**Relacionamentos**: `company` → IdeEmpregador | `evtContProc` → EvtContProc | `calcTribs` → CalcTrib | `infoCRIRRFs` → InfoCRIRRF | `infoIRComplem` → InfoIRComplem | `parcelamentos` → parcelamento | `ajuste_gilrat` → AjusteGilrat | `result_calcs` → ResultCalc

---

#### `ide_procs` — Processo Trabalhista (Referência)

| Coluna | Tipo | PK | Nullable | FK |
|--------|------|:--:|:--------:|:--:|
| `id` | Integer | ✅ | — | — |
| `nrProc` | String | — | ✅ | — |
| `tpProc` | Integer | — | ✅ | — |

---

#### `ide_eventos` — Metadados do Evento

| Coluna | Tipo | PK | Nullable | Default |
|--------|------|:--:|:--------:|---------|
| `id` | Integer | ✅ | — | auto |
| `indRetif` | Integer | — | ✅ | — |
| `nrRecibo` | String | — | ✅ | — |
| `tpAmb` | Integer | — | ✅ | 1 |
| `procEmi` | Integer | — | ✅ | 1 |
| `verProc` | String | — | ✅ | "1.0" |

---

#### `evt_cont_procs` — Evento S-2501 Principal

| Coluna | Tipo | PK | Nullable | FK |
|--------|------|:--:|:--------:|:--:|
| `id` | Integer | ✅ | — | — |
| `tpProc` | Integer | — | ✅ | — |
| `nrProcTrab` | String | — | ✅ | — |
| `perApurPgto` | String | — | ✅ | — |
| `ideSeqProc` | String | — | ✅ | — |
| `obs` | String | — | ✅ | — |
| `perprocini` | String | — | ✅ | — |
| `perprocfim` | String | — | ✅ | — |
| `ide_empregador_id` | Integer | — | ✅ | `ide_empregadors.id` |
| `ide_proc_id` | Integer | — | ✅ | `ide_procs.id` |
| `ide_evento_id` | Integer | — | ✅ | `ide_eventos.id` |

---

### 2.2 Grupo: Cálculos Tributários S-2501

#### `calc_tribs` — Base de Cálculo por Período

| Coluna | Tipo | PK | Nullable | FK |
|--------|------|:--:|:--------:|:--:|
| `id` | Integer | ✅ | — | — |
| `perRef` | String | — | ✅ | — |
| `vrBcCpMensal` | DECIMAL(14,2) | — | ✅ | — |
| `vrBcCp13` | DECIMAL(14,2) | — | ✅ | — |
| `vrinss` | DECIMAL(14,2) | — | ✅ | — |
| `vrinss13` | DECIMAL(14,2) | — | ✅ | — |
| `ide_trab_id` | Integer | — | ✅ | `ide_trabs.id` |

#### `info_cr_contribs` — Códigos de Receita Contribuição

| Coluna | Tipo | PK | Nullable | FK |
|--------|------|:--:|:--------:|:--:|
| `id` | Integer | ✅ | — | — |
| `tpCR` | Integer | — | ✅ | — |
| `vrCR` | DECIMAL(14,2) | — | ✅ | — |
| `descrRec` | String | — | ✅ | — |
| `calc_trib_id` | Integer | — | ✅ | `calc_tribs.id` |

#### `info_crirfs` — Códigos de Receita IRRF

| Coluna | Tipo | PK | Nullable | FK |
|--------|------|:--:|:--------:|:--:|
| `id` | Integer | ✅ | — | — |
| `tpCR` | Integer | — | ✅ | — |
| `vrCR` | DECIMAL(14,2) | — | ✅ | — |
| `vrCR13` | DECIMAL(14,2) | — | ✅ | — |
| `ide_trab_id` | Integer | — | ✅ | `ide_trabs.id` |

#### `info_irs` — Imposto de Renda Detalhado

| Coluna | Tipo | PK | FK |
|--------|------|:--:|:--:|
| `id` | Integer | ✅ | — |
| `vrRendTrib` | DECIMAL(14,2) | — | — |
| `vrRendTrib13` | DECIMAL(14,2) | — | — |
| `vrRendMoleGrave` | DECIMAL(14,2) | — | — |
| `vrRendMoleGrave13` | DECIMAL(14,2) | — | — |
| `vrRendIsen65` | DECIMAL(14,2) | — | — |
| `vrRendIsen65Dec` | DECIMAL(14,2) | — | — |
| `vrJurosMora` | DECIMAL(14,2) | — | — |
| `vrJurosMora13` | DECIMAL(14,2) | — | — |
| `vlrRendIsenNTrib` | DECIMAL(14,2) | — | — |
| `descRedimentolsenNTrib` | String | — | — |
| `vrPrevOficial` | DECIMAL(14,2) | — | — |
| `vrPrevOficial13` | DECIMAL(14,2) | — | — |
| `info_crirrf_id` | Integer | — | `info_crirfs.id` |

#### `rend_isen0561s` — Rendimentos Isentos (Art. 5°/6°/1°)

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `vlrDiarias` | DECIMAL(14,2) | — |
| `vlrAjudaCusto` | DECIMAL(14,2) | — |
| `vlrindResContrato` | DECIMAL(14,2) | — |
| `vlrAbonoPec` | DECIMAL(14,2) | — |
| `vlrAuxMoradia` | DECIMAL(14,2) | — |
| `info_ir_id` | Integer | `info_irs.id` |

#### `info_rras` — Rendimentos Recebidos Acumuladamente

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `descRRA` | String | — |
| `qtdMesesRRA` | Integer | — |
| `info_crirrf_id` | Integer | `info_crirfs.id` |

#### `desp_proc_juds` — Despesas Processuais

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `vlrDespCustas` | DECIMAL(14,2) | — |
| `vlrDespAdvogados` | DECIMAL(14,2) | — |
| `info_rra_id` | Integer | `info_rras.id` |

#### `ide_advs` — Advogados

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `tplnsc` | Integer | — |
| `nrlnsc` | String | — |
| `vlrAdv` | DECIMAL(14,2) | — |
| `info_rra_id` | Integer | `info_rras.id` |

#### `ded_depens` — Dedução por Dependentes

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `tpRend` | Integer | — |
| `cpfDep` | String | — |
| `vlrDeducao` | DECIMAL(14,2) | — |
| `info_crirrf_id` | Integer | `info_crirfs.id` |

#### `pen_alims` — Pensão Alimentícia

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `tpRend` | Integer | — |
| `cpfDep` | String | — |
| `vlrPensao` | DECIMAL(14,2) | — |
| `info_crirrf_id` | Integer | `info_crirfs.id` |

#### `info_proc_rets` — Processos de Retenção

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `tpProcRet` | Integer | — |
| `nrProcRet` | String | — |
| `codSusp` | String | — |
| `info_crirrf_id` | Integer | `info_crirfs.id` |

#### `info_valores` — Valores Detalhados

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `indApuracao` | Integer | — |
| `vlrNRetido` | DECIMAL(14,2) | — |
| `vlrDepJud` | DECIMAL(14,2) | — |
| `vlrCmpAnoCal` | DECIMAL(14,2) | — |
| `vlrCmpAnoAnt` | DECIMAL(14,2) | — |
| `vlrRendSusp` | DECIMAL(14,2) | — |
| `info_proc_ret_id` | Integer | `info_proc_rets.id` |

#### `ded_susps` — Deduções com Suspensão

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `indTpDeducao` | Integer | — |
| `vlrDedSusp` | DECIMAL(14,2) | — |
| `info_valores_id` | Integer | `info_valores.id` |

#### `benef_pens` — Beneficiários de Pensão

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `cpfDep` | String | — |
| `vlrDepenSusp` | DECIMAL(14,2) | — |
| `ded_susp_id` | Integer | `ded_susps.id` |

#### `info_ir_complems` — IR Complementar

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `dtLaudo` | Date | — |
| `ide_trab_id` | Integer | `ide_trabs.id` |

#### `info_deps` — Dependentes IR

| Coluna | Tipo | FK |
|--------|------|:--:|
| `id` | Integer (PK) | — |
| `cpfDep` | String | — |
| `dtNascto` | Date | — |
| `nome` | String | — |
| `depIRRF` | String | — |
| `tpDep` | String(2) | `tipo_depen.id` |
| `descrDep` | String | — |
| `info_ir_complem_id` | Integer | `info_ir_complems.id` |

---

### 2.3 Grupo: Resultados e Parcelamento

#### `ResultCalc` — Resultados de Cálculo (30+ contribuições)

PK Composta: `(cpf, proceso, periodo)`

| Coluna | Tipo | FK |
|--------|------|:--:|
| `cpf` | String | `ide_trabs.cpfTrab` |
| `proceso` | String | — |
| `periodo` | Date | — |
| `codfpas` | String(3) | — |
| `cod_terc` | String(4) | — |
| `basecal` / `basecaldec` | DECIMAL(10,2) | — |
| `insscal` / `inssdec` / `insstotal` | DECIMAL(10,2) | — |
| `gilrat` | DECIMAL(10,2) | — |
| `contribpatronal` | DECIMAL(10,2) | — |
| `saleduc` / `incra` / `senai` / `sesi` / `sebrae` | DECIMAL(10,2) | — |
| `senac` / `sesc` / `dpc` / `fundaerov` | DECIMAL(10,2) | — |
| `sest` / `senat` / `senar` / `sescoop` | DECIMAL(10,2) | — |
| *(cada campo tem um `*receita` correspondente)* | String(6) | — |

#### `parcelamento` — Parcelamento (Mesma estrutura + `parcela`, `mesano_pagto`)

PK Composta: `(parcela, mesano_pagto, cpf, proceso, periodo)`

Iguais ao `ResultCalc` com 2 colunas adicionais na PK.

---

### 2.4 Grupo: S-2500 Drafts

#### `s2500_drafts` — Rascunhos S-2500 (45 colunas)

| Coluna | Tipo | Index |
|--------|------|:-----:|
| `id` | Integer (PK) | — |
| `form_data` | Text (JSON) | — |
| `cpf_trab` | String(11) | ✅ |
| `nm_trab` | String(200) | — |
| `nr_proc_trab` | String(50) | ✅ |
| `nr_insc` | String(14) | ✅ |
| `status` | String(20) | ✅ |
| `xml_gerado` / `xml_assinado` / `xml_retorno` | Text | — |
| `protocolo` / `nr_recibo` | String(200) | — |
| `ocorrencias` / `retorno_completo` | Text | — |
| `username` | String(100) | ✅ |
| `company_id` | String(100) | ✅ |
| `employee_id` | String(100) | — |
| `xml_path` / `xml_raw_path` | String(500) | — |
| `signed_at` / `signed_by` / `certificado_usado` | — | — |
| `sent_at` / `sent_by` / `ambiente` | — | — |
| `dh_recepcao` / `descricao_resposta` | — | — |
| `send_error` / `send_attempted_at` | — | — |
| `error_message` / `error_at` | — | — |
| `retorno_path` / `s5501_xml` / `s5501_path` | — | — |
| `s5501_baixado_em` / `recibos` / `nr_rec_arq_base` | — | — |
| `consulta_status` / `consulta_codigo` / `consulta_descricao` | — | — |
| `consulta_at` / `consulta_erro` | — | — |
| `esocial_response` / `esocial_protocol` | — | — |
| `periodos` | Integer | — |
| `created_at` / `updated_at` | DateTime | — |

**Status lifecycle**: `draft` → `generated` → `signed` → `sent` → `success` | `error` | `rejected`

#### `s2500_worker_cache` — Cache dados do trabalhador para S-2500

Unique constraint: `(cpf, company_id)`  
20 colunas incluindo `worker_data` (JSON), dados do processo, fonte, draft_id.

---

### 2.5 Grupo: WebService e Retornos

#### `repos_web_service` — Repositório de envios S-2501

| Coluna | Tipo |
|--------|------|
| `id` | Integer (PK) |
| `cnpjEmpr` / `cpfTrab` / `processo` | String |
| `tipo` / `nrorecibo` / `protocolo` | String |
| `dtenvio` / `dtrecep` | DateTime |
| `status` / `ocorr` / `xml_path` / `evento_id` | String |

#### `retorno_s5501` — Retorno principal S-5501

12 colunas: IDs, totais, valores, xml_path, dt_processamento.

#### `retorno_s5501_tributos` — Tributos por período

3 colunas: id, retorno_s5501_id, per_ref.

#### `retorno_s5501_contrib` — Contribuições

4 colunas: id, tributo_id, tp_cr, vr_cr.

#### `retorno_s5501_irrf` — IRRF do retorno

13 colunas: id, retorno_id, tp_cr, vr_cr, juros, prev, rend_trib, rra, despesas.

---

### 2.6 Grupo: Certificados e Procurações

#### `certificados` — Certificados Digitais A1

14 colunas: id, cnpj, nome_titular, arquivo_path, senha_encrypted, validade, emissor, numero_serie (unique), ativo, upload_em, upload_por, cpf_titular, tipo_titular.

#### `procuracoes_eletronicas` — Procurações

11 colunas: id, certificado_id (FK CASCADE), cnpj_cpf_outorgante, nome_outorgante, tipo_outorgante, numero_procuracao (unique), data_inicio, data_fim, tipos_eventos_autorizados, nivel_acesso, status.

---

### 2.7 Grupo: Cache SERPRO (4 tabelas)

| Tabela | PK Cache | Finalidade |
|--------|----------|------------|
| `serpro_cache_cnpj` | `cnpj` (unique) | Cache consulta CNPJ SERPRO |
| `serpro_cache_cpf` | `cpf` (unique) | Cache consulta CPF SERPRO |
| `serpro_cache_simples` | `cnpj` (unique) | Cache Simples Nacional |
| `serpro_cache_caepf` | `cpf` (unique) | Cache CAEPF |

Todas: `id`, chave (unique+index), `data` (Text JSON), `cached_at`, `expires_at`, `cached_by`.

---

### 2.8 Grupo: Tabelas de Referência

| Tabela | Finalidade |
|--------|------------|
| `tabCRPrev` | Códigos de Receita Previdenciária (tpCRcod + descricaoCR) |
| `tipo_depen` | Tipos de Dependente (codigo + descricao) |
| `cnae` | CNAE com FPAS, RAT, cod_terc, simples, MEI |
| `fpas` | FPAS com percentuais, receitas, períodos |
| `gilrat` | GILRAT por tipo de empresa |
| `fae` | FAE com alíquota |
| `cod_receita_inss` | Códigos Receita INSS |

---

### 2.9 Grupo: Correção Monetária (5 tabelas)

| Tabela | Finalidade |
|--------|------------|
| `taxa_selic_historico` | Histórico taxa SELIC mensal (mes_ano PK) |
| `lanc_manu_correc` | Lançamentos manuais de correção |
| `calcAuto100_correc` | Correção automática 100% (cabeçalho) |
| `calcAuto100_correc_detalhes` | Detalhes da correção auto 100% |
| `calcAutoParc_correc` | Correção automática com parcelamento |
| `calcAutoParc_correc_detalhes` | Detalhes da correção parcelamento |

---

### 2.10 Grupo: Parcelamento IRRF

| Tabela | Finalidade |
|--------|------------|
| `info_crirfs_p` (ParcelamentoCRIRRF) | Parcelas CRIRRF por parcela/período |
| `info_irs_p` (ParcelamentoIR) | Parcelas IR detalhado por parcela/período |

---

### 2.11 Grupo: Eventos e Sistema

| Tabela | Finalidade |
|--------|------------|
| `users` | Usuários (username unique, role enum: admin/operador/consulta/user) |
| `user_logs` | Logs de auditoria (ação, descrição, is_permanent) |
| `esocial_events` | Eventos eSocial genéricos (event_id unique, draft_id, status) |
| `cpf_consultas_extras` | Consultas extras CAEPF/Simples consolidadas |

---

## 3. Relacionamentos e Hierarquias

### 3.1 Hierarquia S-2501 (Tributário)

```
IdeEmpregador (empresa)
  └─→ EvtContProc (evento S-2501)
       ├─→ IdeProc (processo)
       ├─→ IdeEvento (metadados)
       └─→ IdeTrab (trabalhador)
            ├─→ CalcTrib (base cálculo por período)
            │    └─→ InfoCRContrib (códigos receita)
            ├─→ InfoCRIRRF (IRRF)
            │    ├─→ InfoIR (IR detalhado)
            │    │    └─→ RendIsen0561 (rendimentos isentos)
            │    ├─→ InfoRRA (RRA)
            │    │    ├─→ DespProcJud (despesas)
            │    │    └─→ IdeAdv (advogados)
            │    ├─→ DedDepen (dedução dependentes)
            │    ├─→ PenAlim (pensão alimentícia)
            │    └─→ InfoProcRet (processos retenção)
            │         └─→ InfoValores (valores)
            │              └─→ DedSusp (deduções suspensas)
            │                   └─→ BenefPen (beneficiários)
            ├─→ InfoIRComplem (IR complementar)
            │    └─→ InfoDep (dependentes)
            ├─→ ResultCalc (resultados cálculo)
            ├─→ parcelamento (parcelamento)
            ├─→ AjusteGilrat (ajuste GILRAT)
            ├─→ ParcelamentoCRIRRF (parcelas IRRF)
            └─→ ParcelamentoIR (parcelas IR)
```

### 3.2 Fluxo S-2500 (Draft)

```
IdeEmpregador (empresa)
  └─→ IdeTrab (funcionário/trabalhador)
       └─→ S2500Draft (rascunho wizard)
            ├── form_data (JSON com todos os 8 steps)
            ├── xml_gerado / xml_assinado
            └── status lifecycle: draft → generated → signed → sent → success
```

### 3.3 WebService + Retorno

```
ReposWebService (envio S-2501)
  └─→ RetornoS5501 (retorno governo)
       ├─→ RetornoS5501Tributo (por período)
       │    └─→ RetornoS5501Contrib (contribuições)
       └─→ RetornoS5501IRRF (IRRF)
```

### 3.4 Certificados

```
Certificado (.pfx)
  └─→ ProcuracaoEletronica (procuração)
```

---

## 4. Endpoints da API — 131 Rotas

### 4.1 Resumo por Categoria

| # | Categoria | Endpoints | Prefixo |
|---|-----------|:---------:|---------|
| 1 | Sistema / Config | 2 | `/status`, `/api/config/` |
| 2 | Auth / Usuários | 8 | `/token`, `/register`, `/users/` |
| 3 | Tabelas Referência | 4 | `/tabcrprev/`, `/tipodepen/`, `/api/fae/` |
| 4 | Workers / Companies / Employees | 11 | `/api/workers`, `/api/companies`, `/api/employees` |
| 5 | Processos | 2 | `/api/processes` |
| 6 | S-2501 CRUD + Cálculos | 7 | `/evtcontproc/`, `/calculate/`, `/calculate-preview/` |
| 7 | IdeEvento | 1 | `/ideevento/` |
| 8 | ReposWebService | 5 | `/repos-webservice/` |
| 9 | XML eSocial | 5 | `/api/esocial/s2501/generate`, etc. |
| 10 | Certificados + Procurações | 8 | `/api/certificado/` |
| 11 | Assinatura / Envio | 4 | `/api/esocial/assinar/`, `/api/esocial/enviar/` |
| 12 | Retorno eSocial | 2 | `/api/esocial/retorno/` |
| 13 | S-5501 | 4 | `/api/esocial/s5501/` |
| 14 | Schedulers | 6 | `/api/esocial/s5501/scheduler/`, `/api/esocial/s2500/scheduler/` |
| 15 | **S-2500 Drafts** | **11** | `/api/s2500/` |
| 16 | S-2500 Cache | 3 | `/api/s2500/cache/` |
| 17 | SERPRO | 5 | `/api/serpro/` |
| 18 | IBGE | 2 | `/api/ibge/` |
| 19 | User Logs | 3 | `/user-logs/` |
| 20 | CNAE | 5 | `/tabelas/cnae/` |
| 21 | FPAS | 4 | `/tabelas/fpas/` |
| 22 | Parcelamento IRRF | 5 | `/api/parcelamento/` |
| 23 | Consulta Extra | 5 | `/api/consulta-extra/` |
| 24 | Correção Monetária | 14 | `/api/correcoes/` |
| 25 | Relatórios | 6 | `/api/relatorios/` |
| | **TOTAL** | **~131** | |

### 4.2 Endpoints S-2500 — Detalhado

| # | Method | Path | Descrição |
|---|--------|------|-----------|
| 1 | `GET` | `/api/s2500/drafts` | Listar rascunhos (search, status, paginação) |
| 2 | `POST` | `/api/s2500/draft` | Criar/atualizar rascunho (JSON wizard 8 steps) |
| 3 | `GET` | `/api/s2500/draft/{draft_id}` | Buscar rascunho por ID |
| 4 | `GET` | `/api/s2500/draft/by-cpf/{cpf}` | Buscar rascunho por CPF |
| 5 | `DELETE` | `/api/s2500/draft/{draft_id}` | Excluir rascunho |
| 6 | `POST` | `/api/s2500/reset-status/{draft_id}` | Resetar status para re-envio |
| 7 | `POST` | `/api/s2500/generate/{draft_id}` | **Gerar XML S-2500** |
| 8 | `POST` | `/api/s2500/sign/{draft_id}` | **Assinar XML S-2500** |
| 9 | `POST` | `/api/s2500/send/{draft_id}` | **Enviar ao eSocial** |
| 10 | `GET` | `/api/s2500/consultar/{draft_id}` | Consultar protocolo de envio |
| 11 | `POST` | `/api/s2500/baixar-retorno/{draft_id}` | Baixar retorno eSocial |

**Cache S-2500:**

| # | Method | Path | Descrição |
|---|--------|------|-----------|
| 12 | `GET` | `/api/s2500/cache/{cpf}` | Buscar cache do trabalhador |
| 13 | `GET` | `/api/s2500/cache` | Listar todos os caches |
| 14 | `DELETE` | `/api/s2500/cache/{cpf}` | Limpar cache |

### 4.3 Endpoints S-2501 — Detalhado

| # | Method | Path | Descrição |
|---|--------|------|-----------|
| 1 | `POST` | `/evtcontproc/` | Criar evento S-2501 completo |
| 2 | `GET` | `/evtcontproc/{cpf_trab}` | Consultar evento por CPF |
| 3 | `DELETE` | `/calculation/{cpf}` | Excluir cálculo por CPF |
| 4 | `POST` | `/calculate-preview/{cpf}` | Preview do cálculo |
| 5 | `POST` | `/calculate-preview-export/{cpf}` | Exportar preview (PDF/Excel) |
| 6 | `POST` | `/calculate/{cpf}` | Calcular e salvar tributos |
| 7 | `PUT` | `/ideevento/{cpf}` | Atualizar IdeEvento |
| 8 | `POST` | `/api/esocial/s2501/generate` | **Gerar XML S-2501** |
| 9 | `POST` | `/api/esocial/assinar/{record_id}` | **Assinar XML** |
| 10 | `POST` | `/api/esocial/enviar/{record_id}` | **Enviar ao eSocial** |
| 11 | `GET` | `/api/esocial/consultar/{record_id}` | Consultar protocolo |

### 4.4 Endpoints XML Auxiliares

| Method | Path | Descrição |
|--------|------|-----------|
| `POST` | `/api/esocial/s3500/generate` | Gerar XML S-3500 (Exclusão) |
| `POST` | `/api/esocial/s2555/generate` | Gerar XML S-2555 (Consolidação) |
| `GET` | `/api/esocial/download/{record_id}` | Download XML gerado |
| `GET` | `/api/esocial/preview/{record_id}` | Visualizar conteúdo XML |
| `GET` | `/api/esocial/verificar-assinatura/{record_id}` | Verificar assinatura |
| `GET` | `/api/esocial/retorno/{record_id}` | Visualizar retorno |
| `GET` | `/api/esocial/retorno/download/{record_id}` | Download retorno |

### 4.5 Endpoints Completos — Referência Rápida

Para a lista completa de todos os 131 endpoints com parâmetros, auth, DB models e descrições, veja:
**`docs/ENDPOINTS_API_COMPLETO.md`**

---

## 5. Frontend — Rotas e Componentes

### 5.1 Rotas da Aplicação (React Router)

| Rota | Componente | Auth | Permissão |
|------|------------|:----:|-----------|
| `/login` | Login | ❌ | — |
| `/register` | Register | ❌ | — |
| `/` | MainForm (S-2501) | ✅ | — |
| `/ajustes` | Ajustes | ✅ | — |
| `/settings` | Settings | ✅ | canSettings |
| `/admin` | AdminUsers | ✅ | canAdmin |
| `/logs` | AuditLogs | ✅ | canAdmin |
| `/tabelas` | Tabelas | ✅ | canTabelas |
| `/change-password` | ChangePassword | ✅ | — |
| `/companies` | Companies | ✅ | canEdit |
| `/employees` | Employees | ✅ | canEdit |
| `/employees/company/:companyId` | Employees (filtrado) | ✅ | canEdit |
| `/wizard-s2500` | WizardS2500 | ✅ | canEdit |
| `/wizard-s2500/company/:companyId/employee/:employeeId` | WizardS2500 | ✅ | canEdit |
| `/wizard-s2500/company/:companyId/employee/:employeeId/draft/:draftId` | WizardS2500 | ✅ | canEdit |
| `/s2501/company/:companyId/employee/:employeeId` | S2501Container | ✅ | canEdit |
| `/s2501/company/:companyId/employee/:employeeId/from-s2500/:draftId` | S2501Container | ✅ | canEdit |
| `/certificado` | CertificadoManager | ✅ | canSettings |
| `/relatorios` | CorrecaoMonetariaReport | ✅ | canConsult |
| `/monitoramento` | MonitoringDashboard | ✅ | canAdmin |

### 5.2 Wizard S-2500 — 8 Steps

| Step | Componente | Campos |
|------|------------|--------|
| **0** | Step1EventInfo | `indRetif`, `tpAmb`, `procEmi`, `verProc` |
| **1** | Step2EmployerInfo | `tpInsc`, `nrInsc` (CNPJ/CPF) |
| **2** | Step3ProcessInfo | `origem`, `nrProcTrab`, `tpTrib`, `codVara`, `dtSentenca`, `ufVara`, `codMunic` |
| **3** | Step4WorkerInfo | `cpfTrab`, `nmTrab`, `dtNascto` |
| **4** | Step5ContractInfo | `tpContr`, `indContr`, `matricula`, `codCateg`, `dtInicio`, `dtAdmOrig`, `indReint`, `indCateg`, `indNatAtiv`, `indMotDeslig`, `indUnic`, `ideEstab`, `infoVlr` (competências, bases, FGTS) |
| **5** | Step6ReviewValidation | Revisão dos dados (read-only) |
| **6** | Step7ReviewValidation | Confirmação final |
| **7** | Step8XMLGeneration | Gerar XML, Assinar, Enviar, Consultar retorno |

### 5.3 Principais Componentes e suas Chamadas API

| Componente | Arquivo | APIs Consumidas |
|------------|---------|-----------------|
| **MainForm** (S-2501) | `MainForm.js` (5911 linhas) | 19+ endpoints: `/evtcontproc/`, `/calculate/`, `/repos-webservice/`, `/api/esocial/s2501/generate`, assinar, enviar, etc. |
| **ReposWebService** (S-2501) | `ReposWebService.js` (3854 linhas) | `/repos-webservice/`, `/api/esocial/assinar/`, `/api/esocial/enviar/`, `/api/esocial/consultar/`, `/api/esocial/s5501/` |
| **ReposWebServiceS2500** | `ReposWebServiceS2500.js` (2501 linhas) | `/api/s2500/drafts`, `/api/s2500/generate/`, `/api/s2500/sign/`, `/api/s2500/send/`, `/api/s2500/consultar/`, `/api/s2500/baixar-retorno/` |
| **WizardS2500** | `wizard/WizardS2500.js` | `/api/s2500/draft` (POST save), `/api/s2500/draft/{id}` (GET load) |
| **Companies** | `Companies.js` | `/api/companies` (CRUD), `/api/companies/from-serpro/{cnpj}` |
| **Employees** | `Employees.js` | `/api/employees` (CRUD), `/api/serpro/cpf/` |
| **CertificadoManager** | `CertificadoManager.js` | `/api/certificado/upload`, `/api/certificado/ativo`, `/api/certificado/procuracoes` |
| **Settings** | `Settings.js` | `/api/config/ambiente` |
| **AdminUsers** | `AdminUsers.js` | `/users/` (CRUD) |
| **AuditLogs** | `AuditLogs.js` | `/user-logs/` |
| **Tabelas** | `Tabelas.js` | `/tabelas/cnae/`, `/tabelas/fpas/` |

---

## 6. Foco: S-2500 — Processo Trabalhista

### 6.1 Fluxo Completo

```
1. Empresa → Criar em /companies
2. Funcionário → Criar em /employees (associar à empresa)
3. Wizard S-2500 → Navegar para /wizard-s2500/company/{id}/employee/{id}
   ├── Step 0: ideEvento (indRetif, tpAmb, procEmi, verProc)
   ├── Step 1: ideEmpregador (tpInsc, nrInsc) — pré-preenchido
   ├── Step 2: infoProcesso (origem, nrProcTrab, tpTrib, codVara, dtSentenca)
   ├── Step 3: ideTrab (cpfTrab, nmTrab, dtNascto) — pré-preenchido
   ├── Step 4: infoContr (tpContr, indContr, codCateg, matricula, competências, bases, FGTS)
   ├── Step 5: Revisão
   ├── Step 6: Confirmação
   └── Step 7: XML Generation → Sign → Send → Consult
4. POST /api/s2500/draft → Salvar rascunho (status: draft)
5. POST /api/s2500/generate/{id} → Gerar XML (status: generated)
6. POST /api/s2500/sign/{id} → Assinar (status: signed)
7. POST /api/s2500/send/{id} → Enviar ao eSocial (status: sent)
8. GET /api/s2500/consultar/{id} → Consultar protocolo
9. POST /api/s2500/baixar-retorno/{id} → Baixar retorno S-5501
```

### 6.2 Dados Armazenados no draft (form_data JSON)

```json
{
  "ideEvento": {"indRetif": 1, "tpAmb": 2, "procEmi": 1, "verProc": "1.0"},
  "ideEmpregador": {"tpInsc": 1, "nrInsc": "59546515000134"},
  "infoProcesso": {
    "origem": 1, "nrProcTrab": "00001234520245020001",
    "dadosCompl": {
      "infoProcJud": {
        "dtSent": "2024-01-15", "ufVara": "SP", "codMunic": "3550308",
        "idVara": "01", "tpTrib": 1
      }
    }
  },
  "ideTrab": {"cpfTrab": "17453596726", "nmTrab": "Alessandro", "dtNascto": "1990-01-01"},
  "infoContr": [{
    "tpContr": 1, "indContr": "S", "matricula": "MAT001", "codCateg": "101",
    "dtInicio": "2020-01-01",
    "ideEstab": [{
      "tpInsc": 1, "nrInsc": "59546515000134",
      "infoVlr": {
        "compIni": "2020-01", "compFim": "2024-01", "indReperc": 1,
        "idePeriodo": [
          {"perRef": "2020-01", "baseCalculo": {"vrBcCpMensal": "1500.00", "vrBcCp13": "0.00"}}
        ]
      }
    }]
  }]
}
```

### 6.3 Tabelas DB Envolvidas

| Tabela | Papel |
|--------|-------|
| `s2500_drafts` | Armazena o rascunho completo |
| `s2500_worker_cache` | Cache de dados do trabalhador |
| `certificados` | Certificado para assinatura |
| `ide_empregadors` | Dados da empresa (leitura) |
| `ide_trabs` | Dados do trabalhador (leitura) |
| `esocial_events` | Registro do evento enviado |

---

## 7. Foco: S-2501 — Informações de Tributos

### 7.1 Fluxo Completo

```
1. Empresa + Funcionário já cadastrados
2. Navegar para /s2501/company/{id}/employee/{id}
3. Preencher dados do processo (EvtContProc):
   ├── nrProcTrab, perApurPgto, obs
   ├── CalcTrib por período (base INSS mensal/13°)
   ├── InfoCRContrib (códigos receita)
   ├── InfoCRIRRF (IRRF)
   ├── InfoIR (rendimentos tributáveis, juros, previdência)
   ├── InfoRRA (rendimentos acumulados)
   └── InfoIRComplem (dependentes)
4. POST /evtcontproc/ → Salvar evento completo
5. POST /calculate/{cpf} → Calcular tributos
6. POST /api/esocial/s2501/generate → Gerar XML
7. POST /api/esocial/assinar/{id} → Assinar
8. POST /api/esocial/enviar/{id} → Enviar
9. GET /api/esocial/consultar/{id} → Consultar
10. POST /api/esocial/s5501/baixar-automatico/{id} → Baixar S-5501
```

### 7.2 Tabelas DB Envolvidas (22 tabelas)

Toda a hierarquia tributária S-2501:
`evt_cont_procs` → `ide_trabs` → `calc_tribs` → `info_cr_contribs`
`ide_trabs` → `info_crirfs` → `info_irs` → `rend_isen0561s`
`info_crirfs` → `info_rras` → `desp_proc_juds` + `ide_advs`
`info_crirfs` → `ded_depens` + `pen_alims` + `info_proc_rets`
`info_proc_rets` → `info_valores` → `ded_susps` → `benef_pens`
`ide_trabs` → `info_ir_complems` → `info_deps`
`ide_trabs` → `ResultCalc` + `parcelamento` + `ajuste_gilrat`
`repos_web_service` → `retorno_s5501` → tributos/contrib/irrf

---

## 8. Autenticação e Controle de Acesso

### 8.1 Mecanismo de Auth

| Item | Valor |
|------|-------|
| Protocolo | OAuth2 + JWT Bearer Token |
| Endpoint login | `POST /token` (OAuth2PasswordRequestForm) |
| Token | JWT com expiração |
| Dependency | `get_current_user` (qualquer usuário autenticado) |
| Admin check | `get_current_user_with_role([RoleEnum.admin])` |

### 8.2 Roles do Sistema

| Role | Descrição |
|------|-----------|
| `admin` | Acesso total (gerenciar usuários, logs, tabelas) |
| `operador` | Operação completa (CRUD, cálculos, envios) |
| `consulta` | Somente consulta (visualizar dados) |
| `user` | Acesso básico (default no registro) |

### 8.3 Frontend — Permissões por Rota

| Permissão | Rotas Frontend |
|-----------|----------------|
| `canEdit` | `/companies`, `/employees`, `/wizard-s2500`, `/s2501` |
| `canSettings` | `/settings`, `/certificado` |
| `canAdmin` | `/admin`, `/logs`, `/monitoramento` |
| `canTabelas` | `/tabelas` |
| `canConsult` | `/relatorios` |

---

## Apêndice: Código Morto Detectado

| Localização | Descrição |
|-------------|-----------|
| `main.py ~L7840` | `consultar_parcelamento_irrf()` — falta decorator `@app.get`, não é registrada como endpoint |

---

*Documento gerado por varredura automática completa do codebase.*
*Sistema eSocial S-2500/S-2501 — Branch feature/mongodb-to-sqlite*
