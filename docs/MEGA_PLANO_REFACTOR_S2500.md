# 🔧 MEGA PLANO — REFACTOR S-2500: ELIMINAR DRAFTS

> **Objetivo**: Reestruturar 100% do S-2500 para seguir o padrão do S-2501.  
> **Regra #1**: A palavra "draft" NÃO pode existir em nenhum lugar do código ao final.  
> **Branch**: `feature/s2500-sem-draft`  
> **Impacto**: ~32 arquivos, ~933 referências a "draft"  
> **Data do plano**: 07/03/2026

---

## 📊 MAPA DE IMPACTO

| Camada | Arquivos | Refs a "draft" | Arquivo mais impactado |
|--------|----------|----------------|------------------------|
| Backend Model | 1 (9 classes) | ~15 | `models.py` |
| Backend Rotas | 1 | ~377 | `main.py` (20+ rotas + 5 funções helper) |
| Backend Scheduler | 1 | ~14 | `scheduler_s2500.py` |
| Backend Scripts | 6 | ~86 | `_baseline_tests.py` |
| Frontend Wizard | 13 | ~110 | `WizardS2500.js` (63 refs) |
| Frontend Componentes | 5 | ~229 | `ReposWebServiceS2500.js` (170 refs) |
| Frontend Hooks | 2 | ~37 | `useAutoSave.js` (33 refs) |
| Frontend Routing | 3 | ~65 | `App.js` + `MainForm.js` + `Employees.js` |
| **TOTAL** | **~32 arquivos** | **~933** | — |

---

## 🏗️ ARQUITETURA ATUAL vs NOVA

### ANTES (Draft)
```
s2500_drafts (47 colunas!) ───── MONSTRO: mistura TUDO
  ├─ s2500_ide_evento      (FK draft_id)
  ├─ s2500_ide_empregador  (FK draft_id)
  ├─ s2500_info_processo   (FK draft_id)
  ├─ s2500_ide_trab        (FK draft_id)
  ├─ s2500_info_contr      (FK draft_id) ── com 3 colunas JSON!
  │    ├─ s2500_ide_estab  (FK info_contr_id) ── com 1 coluna JSON!
  │    ├─ s2500_ide_periodo (FK draft_id + info_contr_id) ── com 1 coluna JSON!
  │    └─ s2500_remuneracao (FK info_contr_id)
  └─ esocial_events        (draft_id como String!) ── TABELA MORTA
```

### DEPOIS (Processo) — espelhando S-2501
```
s2500_processos (17 colunas) ───── LIMPO: só dados do processo
  ├─ s2500_ide_evento      (FK processo_id)
  ├─ s2500_ide_empregador  (FK processo_id)
  ├─ s2500_info_processo   (FK processo_id)
  ├─ s2500_ide_trab        (FK processo_id)
  │    └─ ideSeqTrab       (NOVO campo XSD)
  ├─ s2500_info_contr      (FK processo_id)
  │    ├─ s2500_observacoes     (NOVA tabela ← era JSON)
  │    ├─ s2500_mud_categ_ativ  (NOVA tabela ← era JSON)
  │    ├─ s2500_unic_contr     (NOVA tabela ← era JSON)
  │    ├─ s2500_ide_estab  (FK info_contr_id)
  │    │    └─ s2500_abonos     (NOVA tabela ← era JSON)
  │    ├─ s2500_ide_periodo (FK info_contr_id) ── SEM draft_id
  │    │    └─ s2500_info_interm (NOVA tabela ← era JSON)
  │    └─ s2500_remuneracao (FK info_contr_id)
  └─ sucessaoVinc_dtTransf (NOVO campo XSD em info_contr)

s2500_repos_web_service ──── NOVO: envio/XML/retorno/consulta separado
  (FK processo_id → s2500_processos)
```

---

## 📋 FASES DE EXECUÇÃO

---

### 🔵 FASE 1 — Criar tabela `s2500_processos` + migrar dados
**Tipo**: Backend (DB)  
**Risco**: Baixo (só adiciona, não remove nada)  
**Estimativa**: ~30 min

#### O que fazer:
1. **Criar model `S2500Processo`** em `models.py`
   - 17 colunas: id, cpf_trab, nm_trab, nr_proc_trab, nr_insc, status, periodos, username, company_id, employee_id, created_at, updated_at
   - SEM form_data, SEM xml_*, SEM sent_*, SEM signed_*, SEM consulta_*, SEM s5501_*
   
2. **Criar script de migração** `_migrate_fase1_processos.py`
   - `INSERT INTO s2500_processos SELECT id, cpf_trab, nm_trab, nr_proc_trab, nr_insc, status, periodos, username, company_id, employee_id, created_at, updated_at FROM s2500_drafts`
   - Manter os **mesmos IDs** para não quebrar FKs das sub-tabelas

3. **Rodar e verificar**
   - Comparar row counts: `s2500_processos` deve ter mesma contagem que `s2500_drafts` (9 rows)
   - Verificar que todos os IDs batem

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/models.py` | Adicionar class `S2500Processo` (~20 linhas) |
| `python-backend/_migrate_fase1_processos.py` | NOVO script de migração |

#### Critério de conclusão:
- [x] Tabela `s2500_processos` existe com 17 colunas
- [x] 9 registros migrados com IDs idênticos ao `s2500_drafts`
- [x] Backend sobe sem erro

---

### ✅ FASE 2 — Criar tabela `s2500_repos_web_service` + migrar dados de envio ✅ CONCLUÍDA
**Tipo**: Backend (DB)  
**Risco**: Baixo (só adiciona)  
**Estimativa**: ~30 min  
**Status**: ✅ CONCLUÍDA — Tabela criada (47 cols), 1 registro migrado (draft 9 → processo_id=9)

#### O que fazer:
1. **Criar model `S2500ReposWebService`** em `models.py`
   - FK `processo_id → s2500_processos.id`
   - Campos base (como `repos_web_service` do S-2501): cnpjEmpr, cpfTrab, processo, tipo, nrorecibo, protocolo, dtenvio, dtrecep, status_envio, ocorr, xml_path, evento_id
   - Campos extras S-2500: xml_gerado, xml_assinado, xml_retorno, xml_raw_path, signed_at, signed_by, certificado_usado, sent_at, sent_by, ambiente, dh_recepcao, descricao_resposta, retorno_completo, send_error, send_attempted_at, error_message, error_at, retorno_path, nr_rec_arq_base, consulta_*, esocial_*, s5501_*, recibos

2. **Criar script de migração** `_migrate_fase2_repos.py`
   - Para cada `s2500_drafts` que tem `xml_gerado IS NOT NULL` ou `status != 'rascunho'`:
     - INSERT na `s2500_repos_web_service` com os campos de envio extraídos

3. **Rodar e verificar**

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/models.py` | Adicionar class `S2500ReposWebService` (~50 linhas) |
| `python-backend/_migrate_fase2_repos.py` | NOVO script de migração |

#### Critério de conclusão:
- [x] Tabela `s2500_repos_web_service` existe
- [x] Dados de envio dos drafts que tinham XML/protocolo foram migrados
- [x] Backend sobe sem erro

---

### 🔵 FASE 3 — Trocar `draft_id` → `processo_id` em todas as sub-tabelas
**Tipo**: Backend (DB + Models)  
**Risco**: MÉDIO (altera estrutura de tabelas existentes)  
**Estimativa**: ~1h

#### O que fazer:
1. **SQLite não suporta ALTER COLUMN/RENAME COLUMN facilmente**, então para cada tabela:
   - Criar tabela temporária com a nova estrutura (processo_id ao invés de draft_id)
   - Copiar dados: `INSERT INTO nova SELECT ... draft_id AS processo_id ... FROM antiga`
   - DROP tabela antiga
   - RENAME tabela nova para o nome original
   
2. **Tabelas afetadas** (6 tabelas):
   - `s2500_ide_evento` → `draft_id` vira `processo_id` (FK → `s2500_processos.id`)
   - `s2500_ide_empregador` → idem
   - `s2500_info_processo` → idem
   - `s2500_ide_trab` → idem
   - `s2500_info_contr` → idem (tem `draft_id` + `ide_trab_id`)
   - `s2500_ide_periodo` → idem (tem `draft_id` + `info_contr_id`)

3. **Atualizar models em `models.py`**: 
   - Trocar `draft_id` → `processo_id` em 6 classes
   - Trocar FK `s2500_drafts.id` → `s2500_processos.id`
   - Trocar `relationship("S2500Draft"...)` → `relationship("S2500Processo"...)`

4. **Atualizar backrefs**:
   - `S2500Draft` tinha `backref="ide_evento_s2500"` etc → mover para `S2500Processo`

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/models.py` | Alterar 6 classes: trocar `draft_id` → `processo_id` |
| `python-backend/_migrate_fase3_fks.py` | NOVO script: recria 6 tabelas com FK corrigida |

#### Critério de conclusão:
- [x] Nenhuma tabela S-2500 tem coluna `draft_id`
- [x] Todas têm `processo_id` apontando para `s2500_processos`
- [x] Row counts mantidos
- [x] Backend sobe sem erro

---

### 🔵 FASE 4 — Normalizar JSON → tabelas próprias
**Tipo**: Backend (DB + Models)  
**Risco**: Baixo-Médio  
**Estimativa**: ~45 min

#### O que fazer:
1. **Criar 5 novas tabelas** para eliminar colunas JSON:

   | Coluna JSON atual | Nova tabela | Colunas |
   |-------------------|-------------|---------|
   | `s2500_info_contr.observacoes` | `s2500_observacoes` | id, info_contr_id, observacao |
   | `s2500_info_contr.mudCategAtiv` | `s2500_mud_categ_ativ` | id, info_contr_id, codCateg, natAtividade, dtMudCategAtiv |
   | `s2500_info_contr.unicContr` | `s2500_unic_contr` | id, info_contr_id, matUnic, codCateg, dtInicio |
   | `s2500_ide_estab.abono` | `s2500_abonos` | id, ide_estab_id, anoBase |
   | `s2500_ide_periodo.infoInterm` | `s2500_info_interm` | id, ide_periodo_id, dia, hrsTrab |

2. **Script de migração**: parse JSON de cada coluna → INSERT nas novas tabelas

3. **Remover colunas JSON** das tabelas originais (recriando tabela sem elas)

4. **Atualizar models**: remover campos Text, adicionar relationships

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/models.py` | 5 novas classes + remover 5 campos Text + adicionar relationships |
| `python-backend/_migrate_fase4_json.py` | NOVO script: parse JSON → tabelas |

#### Critério de conclusão:
- [x] 5 novas tabelas existem
- [x] Dados JSON migrados para as tabelas
- [x] Colunas JSON removidas das tabelas originais
- [x] Backend sobe sem erro

---

### 🔵 FASE 5 — Adicionar campos XSD faltantes + corrigir tipos
**Tipo**: Backend (DB + Models)  
**Risco**: Baixo  
**Estimativa**: ~20 min

#### O que fazer:
1. **Adicionar 3 campos XSD faltando**:
   - `s2500_ide_trab.ideSeqTrab` → `Column(Integer, nullable=True)`
   - `s2500_info_contr.sucessaoVinc_dtTransf` → `Column(String(10), nullable=True)`
   - `s2500_ide_periodo.baseMudCateg_codCateg` → `Column(String(3), nullable=True)`

2. **Corrigir tipos monetários** em `s2500_ide_periodo` (8 colunas):
   - `vrBcCpMensal`, `vrInss`, `vrBcCp13`, `vrInss13` → `DECIMAL(14,2)` (eram `String(20)`)
   - `vrBcFGTSProcTrab`, `vrBcFGTSSefip`, `vrBcFGTSDecAnt`, `vrBcCPrev` → `DECIMAL(14,2)`
   - Script de migração: converter strings formatadas → decimais

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/models.py` | Adicionar 3 campos + alterar 8 tipos |
| `python-backend/_migrate_fase5_xsd.py` | NOVO script |

#### Critério de conclusão:
- [x] 3 novos campos existem
- [x] 8 campos monetários são DECIMAL(14,2)
- [x] Valores existentes convertidos corretamente
- [x] Backend sobe sem erro

---

### 🔵 FASE 6 — Atualizar TODAS as rotas API (Backend)
**Tipo**: Backend (main.py)  
**Risco**: ALTO (main.py tem 10.219 linhas, ~377 refs a draft)  
**Estimativa**: ~2h

#### O que fazer:
1. **Renomear rotas** (URLs):
   
   | Rota antiga | Rota nova |
   |-------------|-----------|
   | `GET /api/s2500/drafts` | `GET /api/s2500/processos` |
   | `POST /api/s2500/draft` | REMOVER (deprecated) |
   | `GET /api/s2500/draft/{draft_id}` | `GET /api/s2500/processo/{processo_id}` (já existe alias) |
   | `GET /api/s2500/draft/by-cpf/{cpf}` | `GET /api/s2500/processo/by-cpf/{cpf}` |
   | `DELETE /api/s2500/draft/{draft_id}` | `DELETE /api/s2500/processo/{processo_id}` |
   | `POST /api/s2500/reset-status/{draft_id}` | `POST /api/s2500/reset-status/{processo_id}` |
   | `POST /api/s2500/generate/{draft_id}` | `POST /api/s2500/generate/{processo_id}` |
   | `POST /api/s2500/sign/{draft_id}` | `POST /api/s2500/sign/{processo_id}` |
   | `POST /api/s2500/send/{draft_id}` | `POST /api/s2500/send/{processo_id}` |
   | `GET /api/s2500/consultar/{draft_id}` | `GET /api/s2500/consultar/{processo_id}` |
   | `POST /api/s2500/baixar-retorno/{draft_id}` | `POST /api/s2500/baixar-retorno/{processo_id}` |
   | `POST /api/s2500/processos` | MANTER |

2. **Substituir referências no código das rotas**:
   - `S2500Draft` → `S2500Processo` em todas as queries
   - `draft_id` → `processo_id` em todos os parâmetros
   - `draft` → `processo` em todas as variáveis locais
   - `_draft_to_dict()` → `_processo_to_dict()`

3. **Rotas de generate/sign/send/consultar/baixar-retorno**:
   - Ler dados do `S2500Processo` (status, cpf_trab, etc.)
   - Gravar XML/envio/retorno em `S2500ReposWebService` (não mais em `s2500_drafts`)
   - O status no `S2500Processo` continua sendo atualizado (rascunho → xml_gerado → assinado → enviado → aceito/rejeitado)

4. **Funções helper**:
   - `_draft_to_dict()` → `_processo_to_dict()` — L3107
   - `_get_form_data()` → REMOVER (deprecated)
   - `_save_form_data()` → REMOVER (deprecated)
   - `_reconstruct_form_data_from_tables()` — trocar `draft_id` → `processo_id`
   - `_sync_s2500_draft_to_tables()` → REMOVER ou renomear

5. **Rotas de periodos/ide-evento/etc**:
   - Trocar `S2500IdeEvento(draft_id=...)` → `S2500IdeEvento(processo_id=...)`
   - Em todas as 6 sub-tabelas

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/main.py` | ~377 substituições em rotas S-2500 (L3107-L6100) |

#### Critério de conclusão:
- [x] ZERO referências a "draft" nas rotas S-2500
- [x] Novas rotas `/api/s2500/processos` funcionando
- [x] Generate/sign/send gravam em `s2500_repos_web_service`
- [x] Backend sobe sem erro
- [x] Testar: criar processo, salvar steps, gerar XML, verificar DB

---

### 🔵 FASE 7 — Atualizar Frontend: Wizard + Context + Hooks
**Tipo**: Frontend (React)  
**Risco**: ALTO (muitos arquivos interconectados)  
**Estimativa**: ~2h

#### O que fazer:

**7.1 — WizardContext.js** (262 linhas, 21 refs)
- Renomear state: `draftId` → `processoId`, `setDraftId` → `setProcessoId`
- Renomear prop: `existingDraft` → `existingProcesso` (ou `existingProcessoId`)
- Atualizar todas as referências internas

**7.2 — WizardS2500.js** (603 linhas, 63 refs)
- Trocar todas as chamadas API:
  - `GET /api/s2500/drafts` → `GET /api/s2500/processos`
  - `GET /api/s2500/draft/{id}` → `GET /api/s2500/processo/{id}`
  - `DELETE /api/s2500/draft/{id}` → `DELETE /api/s2500/processo/{id}`
- Renomear variáveis: `draft`, `drafts`, `draftId`, `existingDraft`, `loadedDraft` → equivalentes com "processo"
- Renomear estados: `searchDrafts`, `loadDraftModal`, etc
- Textos na UI: "Rascunho" → "Processo", "Novo Rascunho" → "Novo Processo"

**7.3 — Step7Validation.js** (620 linhas, 4 refs)
- Trocar `draftId` → `processoId` (vem do context)
- Trocar referências a `draft_id` no response da API

**7.4 — Step8XMLGeneration.js** (725 linhas, 20 refs)
- Trocar `POST /api/s2500/draft` → `POST /api/s2500/processos`
- Trocar `DELETE /api/s2500/draft/{id}` → `DELETE /api/s2500/processo/{id}`
- Trocar todas as variáveis `draftId`/`draft`

**7.5 — Step6BaseTributos.js** (1.273 linhas, 1 ref)
- Renomear referência mínima a draft

**7.6 — Step4WorkerInfo.js** (396 linhas, 1 ref)
- Renomear referência mínima a draft

**7.7 — useStepSave.js** (217 linhas, 4 refs)
- `savedDraftId` → `savedProcessoId`
- `response.data.draft_id` → `response.data.processo_id`

**7.8 — useAutoSave.js** (242 linhas, 33 refs)
- **DELETAR INTEIRO** — é deprecated, não é mais usado

**7.9 — LoadDraftModal.js** (185 linhas, 18 refs) + LoadDraftModal.css (246 linhas)
- Renomear para `LoadProcessoModal.js` / `.css`
- Trocar todas referências internas

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `frontend/src/components/wizard/WizardContext.js` | ~21 substituições |
| `frontend/src/components/wizard/WizardS2500.js` | ~63 substituições |
| `frontend/src/components/wizard/Step7Validation.js` | ~4 substituições |
| `frontend/src/components/wizard/Step8XMLGeneration.js` | ~20 substituições |
| `frontend/src/components/wizard/Step6BaseTributos.js` | ~1 substituição |
| `frontend/src/components/wizard/Step4WorkerInfo.js` | ~1 substituição |
| `frontend/src/hooks/useStepSave.js` | ~4 substituições |
| `frontend/src/hooks/useAutoSave.js` | **DELETAR** |
| `frontend/src/components/LoadDraftModal.js` | Renomear + ~18 substituições |
| `frontend/src/components/LoadDraftModal.css` | Renomear + ~2 substituições |

#### Critério de conclusão:
- [x] ZERO referências a "draft" em todo o wizard
- [x] `useAutoSave.js` deletado
- [x] Frontend compila sem erro
- [x] Wizard abre, navega pelos steps

---

### 🔵 FASE 8 — Atualizar Frontend: Repositório S-2500 + S2500Selector
**Tipo**: Frontend (React)  
**Risco**: ALTO (ReposWebServiceS2500.js tem 2.615 linhas, 170 refs!)  
**Estimativa**: ~2h

#### O que fazer:

**8.1 — ReposWebServiceS2500.js** (2.615 linhas, 170 refs)
- Trocar **todas** as chamadas API:
  - `GET /api/s2500/drafts` → `GET /api/s2500/processos`
  - `POST /api/s2500/generate/{draftId}` → `POST /api/s2500/generate/{processoId}`
  - `POST /api/s2500/sign/{draftId}` → idem
  - `POST /api/s2500/send/{draftId}` → idem
  - `GET /api/s2500/consultar/{draftId}` → idem
  - `POST /api/s2500/baixar-retorno/{draftId}` → idem
  - `POST /api/s2500/reset-status/{draftId}` → idem
  - `DELETE /api/s2500/draft/{draftId}` → `DELETE /api/s2500/processo/{processoId}`
- Renomear TODAS variáveis: `draft` → `processo`, `draftId` → `processoId`, `drafts` → `processos`, `selectedDraft` → `selectedProcesso`
- Atualizar textos na UI: "Rascunho" → "Processo"
- Ajustar leitura de dados: campos de envio agora vêm de `s2500_repos_web_service` (a API vai retornar junto)

**8.2 — S2500Selector.js** (349 linhas, 33 refs)
- Mesmo tratamento: `draft` → `processo` em variáveis e API calls

**8.3 — Employees.js** (600 linhas, 5 refs)
- Trocar navegação: `/s2500/.../draft/{id}` → `/s2500/.../processo/{id}`

**8.4 — App.js** (327 linhas, 2 refs)
- Trocar rota: `/s2500/.../draft/:draftId` → `/s2500/.../processo/:processoId`
- Trocar rota: `/s2501/.../from-s2500/:draftId` → `/s2501/.../from-s2500/:processoId`

**8.5 — MainForm.js** (5.911 linhas, 1 ref)
- `fromS2500DraftId` → `fromS2500ProcessoId`

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `frontend/src/components/ReposWebServiceS2500.js` | ~170 substituições |
| `frontend/src/components/S2500Selector.js` | ~33 substituições |
| `frontend/src/components/Employees.js` | ~5 substituições |
| `frontend/src/App.js` | ~2 substituições |
| `frontend/src/MainForm.js` | ~1 substituição |
| `frontend/src/components/ReposWebService.css` | ~1 substituição (classe CSS) |

#### Critério de conclusão:
- [x] ZERO referências a "draft" no Repositório e Selector
- [x] Frontend compila sem erro
- [x] Repositório S-2500 abre, lista processos
- [x] Ações (gerar XML, assinar, enviar, consultar) funcionam

---

### 🔵 FASE 9 — Atualizar Backend: Scheduler S-2500
**Tipo**: Backend  
**Risco**: Médio  
**Estimativa**: ~30 min

#### O que fazer:
1. **scheduler_s2500.py** (358 linhas, 14 refs)
   - Trocar queries de `EsocialEvent` → `S2500ReposWebService`
   - Trocar `draft_id` → `processo_id` nas variáveis
   - Trocar queries de `S2500Draft` → `S2500Processo`

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/scheduler_s2500.py` | ~14 substituições |

#### Critério de conclusão:
- [x] Scheduler funciona sem referências a draft
- [x] Backend sobe sem erro

---

### 🔵 FASE 10 — Eliminar tabelas e código morto (Cleanup)
**Tipo**: Backend + DB  
**Risco**: Baixo (tudo já foi migrado)  
**Estimativa**: ~30 min

#### O que fazer:
1. **DROP TABLE** `s2500_drafts` — todos os dados já estão em `s2500_processos` + `s2500_repos_web_service`
2. **DROP TABLE** `esocial_events` — tabela duplicada/morta
3. **Remover models** de `models.py`:
   - Remover `class S2500Draft`
   - Remover `class EsocialEvent`
4. **Limpar `s2500_worker_cache`**: remover coluna `draft_id`
5. **Deletar scripts deprecated**:
   - `_clear_s2500_blob_data.py` (limpava form_data)
   - `_migrate_periodos.py` (migrava de JSON blob)
   - `_restore_draft5.py`, `_reset_draft5.py`, `_fix_draft5_*.py`
   - `_audit_db.py` (auditava form_data)
   - `_compare_arch.py`, `_check_draft5.py`
6. **Deletar exemplo deprecated**:
   - `frontend/src/examples/MainForm_AutoSave_Example.js`

#### Arquivos alterados/deletados:
| Arquivo | Ação |
|---------|------|
| `python-backend/models.py` | Remover 2 classes (~80 linhas) |
| `python-backend/_clear_s2500_blob_data.py` | DELETAR |
| `python-backend/_migrate_periodos.py` | DELETAR |
| `python-backend/_restore_draft5.py` | DELETAR |
| `python-backend/_reset_draft5.py` | DELETAR |
| `python-backend/_fix_draft5_content.py` | DELETAR |
| `python-backend/_fix_draft5_period.py` | DELETAR |
| `python-backend/_audit_db.py` | DELETAR |
| `python-backend/_compare_arch.py` | DELETAR |
| `python-backend/_check_draft5.py` | DELETAR |
| `frontend/src/examples/MainForm_AutoSave_Example.js` | DELETAR |

#### Critério de conclusão:
- [x] Tabelas `s2500_drafts` e `esocial_events` não existem mais
- [x] Nenhum model referencia draft
- [x] Backend sobe sem erro
- [x] Frontend compila sem erro

---

### 🔵 FASE 11 — Atualizar testes e scripts auxiliares
**Tipo**: Backend  
**Risco**: Baixo  
**Estimativa**: ~30 min

#### O que fazer:
1. **`_baseline_tests.py`** (333 linhas, 48 refs)
   - Trocar todos os endpoints: `/api/s2500/draft*` → `/api/s2500/processo*`
   - Trocar queries: `s2500_drafts` → `s2500_processos`
   
2. **`_test_new_endpoints.py`** (190 linhas, 5 refs)
   - Trocar `draft_id` → `processo_id`
   
3. **`verify_tables.py`** (20 linhas, 1 ref)
   - Trocar `s2500_drafts` → `s2500_processos` na lista de tabelas esperadas
   - Adicionar `s2500_repos_web_service`, `s2500_observacoes`, etc.

4. **`_repair_db.py`** (176 linhas, 1 ref)
   - Ajustar referência a `s2500_drafts`

#### Arquivos alterados:
| Arquivo | Alteração |
|---------|-----------|
| `python-backend/_baseline_tests.py` | ~48 substituições |
| `python-backend/_test_new_endpoints.py` | ~5 substituições |
| `python-backend/verify_tables.py` | ~2 substituições |
| `python-backend/_repair_db.py` | ~1 substituição |

#### Critério de conclusão:
- [x] Todos os scripts de teste rodam sem erro
- [x] ZERO referências a "draft" em qualquer script

---

### 🔵 FASE 12 — Verificação final + grep "draft"
**Tipo**: QA  
**Risco**: Nenhum  
**Estimativa**: ~15 min

#### O que fazer:
1. **Grep completo**: `grep -ri "draft" --include="*.py" --include="*.js" --include="*.jsx" --include="*.css"` → ZERO matches (exceto docs/md)
2. **Verificar DB**:
   - `SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%draft%'` → ZERO
   - `SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 's2500%'` → lista nova
3. **Testar fluxo completo E2E**:
   - Criar processo via wizard
   - Preencher todos os steps
   - Gerar XML
   - Verificar repositório
4. **Commit final**

#### Critério de conclusão:
- [x] ZERO "draft" em todo o código-fonte (*.py, *.js, *.jsx, *.css)
- [x] ZERO tabelas com "draft" no nome
- [x] Fluxo E2E funciona do inicio ao fim
- [x] Commit feito na branch `feature/s2500-sem-draft`

---

## 📆 RESUMO GERAL

| Fase | Descrição | Tipo | Risco | Tempo |
|------|-----------|------|-------|-------|
| 1 | Criar `s2500_processos` + migrar | Backend DB | Baixo | 30 min |
| 2 | Criar `s2500_repos_web_service` + migrar | Backend DB | Baixo | 30 min |
| 3 | Trocar `draft_id` → `processo_id` | Backend DB | Médio | 1h |
| 4 | Normalizar JSON → tabelas | Backend DB | Baixo-Médio | 45 min |
| 5 | Campos XSD + tipos DECIMAL | Backend DB | Baixo | 20 min |
| 6 | Atualizar rotas API | Backend Code | Alto | 2h |
| 7 | Atualizar Wizard + Hooks | Frontend | Alto | 2h |
| 8 | Atualizar Repos + Selector | Frontend | Alto | 2h |
| 9 | Atualizar Scheduler | Backend Code | Médio | 30 min |
| 10 | Cleanup: DROP tables + deletar scripts | All | Baixo | 30 min |
| 11 | Atualizar testes | Backend | Baixo | 30 min |
| 12 | Verificação final + grep | QA | Nenhum | 15 min |
| **TOTAL** | | | | **~11h** |

---

## ⚠️ REGRAS DURANTE A EXECUÇÃO

1. **NUNCA tocar no S-2501** — ele funciona perfeitamente
2. **Backup do DB antes de cada fase** — `cp s2501.db s2501.db.bak_faseN`
3. **Testar backend sobe** após cada fase de DB
4. **Testar frontend compila** após cada fase de frontend
5. **Commit após cada fase** para poder reverter se necessário
6. **A palavra "draft" não pode aparecer** em nenhum lugar do código ao final (exceto docs explicativos)
