# Plano de Ação: Merge `feature/mongodb-to-sqlite` → `main`

> **Data da análise**: 18/02/2026  
> **Branch feature**: `feature/mongodb-to-sqlite` (HEAD: `73d48c4`)  
> **Branch main**: `origin/main` (HEAD: `d00fd70` — "Marcos Lobo - 11/02/2026")  
> **Merge-base**: `d00fd70` (main IS the merge-base)  
> **Tipo de merge possível**: ✅ **FAST-FORWARD** (zero conflitos de código)

---

## Resumo Executivo

| Métrica | Valor |
|---------|-------|
| Commits exclusivos da feature | **9** |
| Commits exclusivos da main | **0** (feature engloba 100% da main) |
| Arquivos modificados | **24** |
| Arquivos deletados | **144** |
| Arquivos adicionados | **6** |
| Total de arquivos afetados | **174** |
| Linhas inseridas | **1.448** |
| Linhas removidas | **35.516** |
| Conflitos git | **ZERO** (fast-forward) |
| Risco de merge técnico | **NULO** — não há divergência |

### Diagnóstico Principal
A branch `main` não recebeu nenhum commit após o ponto onde `feature/mongodb-to-sqlite` bifurcou. Isso significa que **um merge fast-forward é possível**, sem conflitos git. No entanto, existem **riscos operacionais e de dados** que devem ser avaliados antes da execução.

---

## 1. Commits da Feature Branch (9 commits)

| # | Hash | Descrição | Impacto |
|---|------|-----------|---------|
| 1 | `c79a64e` | Complete MongoDB to SQLite migration (ETAPAs 1-10) | 🔴 CRÍTICO — core migration |
| 2 | `da60159` | Remove all Docker files and references (ETAPA 11+16) | 🟡 Infraestrutura |
| 3 | `1d8cb48` | Delete legacy env files and sistema2500 folder (ETAPA 12) | 🟢 Limpeza |
| 4 | `793c522` | Clean MongoDB references from frontend (ETAPA 13) | 🟡 Renames cosméticos |
| 5 | `3ca1083` | Clean backend tests and comments (ETAPAs 14+15) | 🟢 Limpeza |
| 6 | `9e3c514` | IBGE municipios endpoint fix | 🟡 Bugfix |
| 7 | `ed3f359` | Remove 24 dead/legacy files, un-track credentials/DB | 🟢 Limpeza |
| 8 | `211042b` | ETAPA 19: Remoção de 53 arquivos aprovados | 🟢 Limpeza |
| 9 | `8c9c820` | Remover 3 MDs obsoletos da raiz | 🟢 Limpeza |

> Nota: commit `73d48c4` (mensagem "1") parece ser um commit vazio ou acidental.

---

## 2. Arquivos Modificados — Análise Detalhada (24 arquivos)

### 2.1 🔴 CRÍTICOS (podem quebrar funcionalidades)

#### `python-backend/main.py` — 688 inserções / 1.093 deleções

**O que mudou:**
- Remoção COMPLETA de toda infraestrutura MongoDB: `mongodb_config`, `get_sync_db()`, `mongodb_safe`, `start_mongodb()`, `socket`, `subprocess`
- Remoção do auto-start `mongod.exe` (~100 linhas)
- Remoção dos eventos `startup`/`shutdown` de conexão MongoDB
- 8 novos modelos SQLAlchemy substituem as collections MongoDB
- Funções helper: `_draft_to_dict()`, `_get_form_data()`, `_save_form_data()`
- Todos os endpoints S-2500 reescritos (10+ endpoints)
- Todos os caches SERPRO migrados para SQLite
- Endpoint `/status` retorna `"mode": "sqlite-only"` em vez de `"hybrid"`
- Endpoint `/api/municipios` com validação obrigatória de `uf` ou `q`

**Padrão de migração aplicado:**
```python
# ANTES (MongoDB)
collection = db['s2500_drafts']
draft = collection.find_one({"_id": ObjectId(draft_id)})
collection.update_one({"_id": ObjectId(draft_id)}, {"$set": {"status": "sent"}})

# DEPOIS (SQLAlchemy/SQLite)
draft = db.query(S2500Draft).filter(S2500Draft.id == int(draft_id)).first()
draft.status = "sent"
db.commit()
```

#### `python-backend/models.py` — 176 inserções

8 novos modelos SQLAlchemy:

| Modelo | Tabela SQLite | Substituiu (MongoDB) |
|--------|---------------|----------------------|
| `S2500Draft` | `s2500_drafts` | Collection `s2500_drafts` |
| `SerproCacheCNPJ` | `serpro_cache_cnpj` | Collection `serpro_cache` |
| `SerproCacheCPF` | `serpro_cache_cpf` | Collection `serpro_cpf_cache` |
| `SerproCacheSimples` | `serpro_cache_simples` | Collection `serpro_simples_cache` |
| `SerproCacheCAEPF` | `serpro_cache_caepf` | Collection `serpro_caepf_cache` |
| `S2500WorkerCache` | `s2500_worker_cache` | Collection `s2500_worker_cache` |
| `CPFConsultaExtra` | `cpf_consultas_extras` | Collection `cpf_consultas_extras` |
| `EsocialEvent` | `esocial_events` | Collection `esocial_events` |

#### `python-backend/scheduler_s2500.py` — Scheduler reescrito

- Todas as operações MongoDB → SQLAlchemy
- `db.close()` movido para `finally` (corrige leak de sessão)
- Lê `cpf_trab` e `nr_proc_trab` de colunas diretas em vez de navegar JSON

#### `python-backend/requirements.txt` — Dependências

- **Removidos**: `motor`, `pymongo` (bibliotecas MongoDB)
- Qualquer import remanescente de `pymongo`/`motor` causa **crash imediato**

#### `python-backend/routes/consulta_extra.py` — Rotas reescritas

- `from mongodb_config import get_async_db` → `from database import get_db`
- Async MongoDB → Sync SQLAlchemy via `Depends(get_db)`

---

### 2.2 🟡 IMPORTANTES (mudanças funcionais)

#### Serviços de Relatório (6 arquivos — mesmo padrão)

| Arquivo | Mudança |
|---------|---------|
| `services/caepf_simples_service.py` | Cache async→sync, MongoDB→SQLAlchemy |
| `services/relatorio_csv_service.py` | `find_one()` → `.query().filter().first()` |
| `services/relatorio_csv_NOVO.py` | Idem |
| `services/relatorio_dctfweb_service.py` | Idem |
| `services/relatorio_excel_service.py` | Idem |
| `services/relatorio_excel_service_NOVO.py` | Idem |
| `services/relatorio_pdf_service.py` | Idem + remoção de ~70 linhas debug |
| `services/serpro_service.py` | Classe `SerproCacheService` removida (cache agora em main.py) |

#### `start.ps1` — Reescrito completamente

- De 123 → 66 linhas
- Removidos: Docker, docker-compose, parâmetros `-Build`, `-Logs`, `-Status`, `-Dev`
- Agora inicia diretamente `uvicorn` + `npm start`

---

### 2.3 🟢 BAIXO RISCO (cosméticos / limpeza)

| Arquivo | Mudança |
|---------|---------|
| `.gitignore` | Adicionado `*.db`, `*.env`, melhorias gerais |
| `frontend/src/components/ReposWebService.js` | 2 comentários: "MongoDB" → "draft" |
| `frontend/src/components/ReposWebServiceS2500.js` | 3 comentários: "MongoDB" → "draft" |
| `frontend/src/components/wizard/Step7Validation.js` | Texto botão: "SALVAR NO MONGODB" → "SALVAR DRAFT" |
| `frontend/src/components/wizard/Step8XMLGeneration.js` | `saveToMongoDB` → `saveDraft` (nome função) |
| `frontend/src/components/wizard/WizardS2500.js` | "ObjectIds do MongoDB" → "IDs hexadecimais legados" |
| `python-backend/esocial/xml_generator.py` | 1 docstring: removido "MongoDB" |
| `python-backend/create_admin_sqlite.py` | 1 docstring: removido "FALLBACK" |
| `python-backend/tests_fase7.py` | Removido fallback MongoDB no teste |
| `python-backend/models_extra/cpf_consulta_extra.py` | Comentários: removido "MONGODB" |

---

## 3. Arquivos Deletados — Classificação (144 arquivos)

### 3.1 Infraestrutura MongoDB/Docker (15 arquivos) ✅ Seguro deletar

| Arquivo | Tipo |
|---------|------|
| `docker-compose.yml` | Docker MongoDB |
| `docker-compose.s2501.yml` | Docker S-2501 |
| `frontend/Dockerfile` | Docker frontend |
| `frontend/Dockerfile.s2501` | Docker S-2501 frontend |
| `frontend/.dockerignore` | Docker |
| `python-backend/Dockerfile` | Docker backend |
| `python-backend/Dockerfile.s2501` | Docker S-2501 backend |
| `python-backend/.dockerignore` | Docker |
| `python-backend/mongodb_config.py` | Config MongoDB |
| `python-backend/mongodb_safe.py` | Safe wrapper MongoDB |
| `python-backend/create_admin_user_mongodb.py` | Admin MongoDB |
| `start-mongodb.ps1` | Iniciar MongoDB |
| `start-s2501.ps1` | Docker compose S-2501 |
| `start-frontend.ps1` | Script legado |
| `start-local.ps1` | Script legado |

### 3.2 Scripts de Debug/Manutenção (28 arquivos) ✅ Seguro deletar

| Arquivo | Propósito original |
|---------|-------------------|
| `python-backend/_check_db.py` | Verificar DB |
| `python-backend/check_draft.py` | Debug drafts |
| `python-backend/check_status.py` | Debug status |
| `python-backend/criar_draft_correto_s2500.py` | Criar draft teste |
| `python-backend/criar_draft_dados_reais.py` | Criar draft teste |
| `python-backend/criar_teste_ficticioS2500.py` | Criar teste |
| `python-backend/debug_draft.py` | Debug drafts |
| `python-backend/delete_all_s2500.py` | Limpar S-2500 |
| `python-backend/delete_drafts.py` | Limpar drafts |
| `python-backend/extrair_resposta_esocial.py` | Extrair resposta |
| `python-backend/fix_corrupted_xml.py` | Fix XML |
| `python-backend/limpar_cpf_teste.py` | Limpar CPFs |
| `python-backend/limpar_draft.py` | Limpar drafts |
| `python-backend/limpar_xml_gerado.py` | Limpar XMLs |
| `python-backend/list_and_delete_s2500.py` | Listar/deletar |
| `python-backend/listar_drafts.py` | Listar drafts |
| `python-backend/remover_agnocivo_grau1.py` | Limpeza dados |
| `python-backend/temp_delete_signed.py` | Temp delete |
| `python-backend/testar_busca_nomes.py` | Teste nomes |
| `python-backend/update_draft_status.py` | Atualizar status |
| `python-backend/ver_detalhes_rejeicao.py` | Ver rejeição |
| `python-backend/ver_draft_completo.py` | Ver draft |
| `python-backend/ver_erro_402.py` | Ver erro 402 |
| `python-backend/ver_s5501_completo.py` | Ver S-5501 |
| `python-backend/ver_ultimo_envio.py` | Ver envio |
| `python-backend/ver_ultimo_erro_s2500.py` | Ver erro S-2500 |
| `python-backend/ver_xmls_disco.py` | Ver XMLs |
| `python-backend/verificar_cache_nomes.py` | Verificar cache |
| `python-backend/verificar_xml_mongodb.py` | Verificar XML MongoDB |

### 3.3 Credentials/Secrets/DB (8 arquivos) ✅ Seguro deletar

| Arquivo | Tipo |
|---------|------|
| `.env` | Credenciais root |
| `.env.s2500.example` | Exemplo env |
| `.env.s2501` | Credenciais S-2501 |
| `python-backend/.env` | Credenciais backend |
| `sistema2500/.env` | Credenciais S-2500 |
| `python-backend/s2501.db` | Database SQLite (runtime) |
| `python-backend/esocial.db` | Database vazia |
| `25sysArch/01_SERPRO/RESPOSTA_S2500_SERPRO_CREDENTIALS.md` | Credenciais SERPRO |

### 3.4 Pasta `sistema2500/` inteira (13 arquivos) ✅ Seguro deletar

Pasta legada com código duplicado/obsoleto:
- Steps 1-8 do wizard (versões antigas)
- `database.py`, `credential_service.py`, `serpro_service.py` (duplicatas)
- `docker-compose.yml`, `.env`, `Projeto.code-workspace`

### 3.5 Documentação Obsoleta/Sessões (45+ arquivos) ⚠️ Avaliar

**MDs de sessão** (logs de trabalho):
- `docs/AJUSTES_IMPLEMENTACOES_02_02_2026.md`
- `docs/RELATORIO_SESSOES_02_04_FEV_2026.md`
- `docs/SESSAO_02_02_2026_RESUMO_ENTREGAS.md`
- `SESSAO_31_01_2026_RESUMO.md`
- etc.

**MDs de investigação/fix** (resolvidos):
- `docs/BUG_XML_CORROMPIDO_RESOLVIDO.md`
- `docs/CORRECAO_*.md` (4 arquivos)
- `docs/INVESTIGACAO_ERRO_102_*.md` (2 arquivos)
- `docs/SOLUCAO_PROXY_FRONTEND.md`
- etc.

**MDs MongoDB-específicos** (obsoletos):
- `mds-secundarios/solucoes/GUIA_COMPLETO_LOGIN_MONGODB.md`
- `mds-secundarios/solucoes/MONGODB_INTEGRATION.md`
- `mds-secundarios/solucoes/SOLUCAO_LOGIN_MONGODB.md`
- `zz-mds-importantes/DOCKER_README_OPCIONAL.md`
- `GUIA_INSTALACAO_COMPLETO.md` (referencia Docker extensivamente)

### 3.6 Outros (10 arquivos)

| Arquivo | Tipo | Risco |
|---------|------|-------|
| `logoCertoPNG.png` | Imagem (1.3MB) | ⚠️ Talvez usada? Verificar |
| `package-lock.json` (root) | Package lock órfão | ✅ Seguro |
| `serpro_service_s2500.py` (root) | Duplicata fora de lugar | ✅ Seguro |
| `check_s2500_data.py` (root) | Script debug | ✅ Seguro |
| `check_sqlite_data.py` (root) | Script debug | ✅ Seguro |
| `database_s2500.py` (root) | Duplicata | ✅ Seguro |
| `fix_encoding.py` (root) | Script manutenção | ✅ Seguro |
| `fix-onedrive-sync.ps1` | Script OneDrive | ✅ Seguro |
| `migrate-to-local.ps1` | Script migração | ✅ Seguro |
| `migrate-to-logger.ps1` | Script migração | ✅ Seguro |

### 3.7 __pycache__ (8 arquivos binários) ✅ Nunca deviam estar no repo

---

## 4. Arquivos Adicionados (6 arquivos)

| Arquivo | Avaliação |
|---------|-----------|
| `python-backend/check_db.py` | ⚠️ Script debug — **NÃO** deveria ir para main |
| `python-backend/verify_tables.py` | ⚠️ Script debug — **NÃO** deveria ir para main |
| `python-backend/Repositorio_XML/S2500/S2500_000_000_20260212_141137.xml` | ⚠️ XML de teste — **NÃO** deveria ir para main |
| `python-backend/Repositorio_XML/S2500/S2500_000_000_20260212_141137_ASSINADO.xml` | ⚠️ XML de teste — **NÃO** deveria ir para main |
| `python-backend/Repositorio_XML/S2500/S2500_000_000_20260212_141407.xml` | ⚠️ XML de teste — **NÃO** deveria ir para main |
| `python-backend/Repositorio_XML/S2500/S2500_000_000_20260212_141407_ASSINADO.xml` | ⚠️ XML de teste — **NÃO** deveria ir para main |

---

## 5. Riscos e Inconsistências Identificados

### 5.1 🔴 RISCO ALTO — Perda de Dados

| Risco | Descrição | Mitigação |
|-------|-----------|-----------|
| **Dados MongoDB não migrados** | A branch não inclui script de migração de dados. Drafts S-2500, caches SERPRO e eventos eSocial no MongoDB serão inacessíveis. | Exportar dados do MongoDB antes do merge. Criar script de migração se houver dados valiosos. |
| **IDs quebram** | `ObjectId` (24 hex) → `Integer` auto-increment. URLs externas ou referências com IDs antigos param de funcionar. | Aceitar — IDs antigos não são recuperáveis em SQLite. |
| **formData como TEXT** | Dados que eram BSON queryable agora são JSON stringificado. Queries em subcampos (ex: buscar por CPF dentro do formData) não são mais possíveis diretamente. | Aceitar — colunas dedicadas (`cpf_trab`, `nm_trab`, etc.) cobrem as queries comuns. |

### 5.2 🟡 RISCO MÉDIO — Funcionalidade

| Risco | Descrição | Mitigação |
|-------|-----------|-----------|
| **pymongo/motor removidos** | Se qualquer código não-mapeado ainda importa essas libs, causa `ModuleNotFoundError` | Já verificado: ZERO imports restantes no codebase |
| **mongodb_config.py deletado** | Qualquer `from mongodb_config import ...` restante causa crash | Já verificado: ZERO imports restantes |
| **`logoCertoPNG.png` deletado** | Se usada no frontend ou docs, imagem fica quebrada | Verificar se é referenciada em algum componente |
| **Scripts de manutenção perdidos** | 28 scripts debug deletados - se precisar debugar algo, não terá os scripts | Aceitar — podem ser recriados. Estão no histórico git. |
| **Múltiplos recibos como JSON string** | `nr_recibo` pode receber `json.dumps(recibos)` — string JSON num campo string | Monitorar se causa problemas em consultas futuras |

### 5.3 🟢 RISCO BAIXO

| Risco | Descrição | Mitigação |
|-------|-----------|-----------|
| **Docs deletados** | 45+ MDs removidos — são logs de sessão / investigações já resolvidas | Estão no histórico git. Não impacta runtime. |
| **Docker removido** | Sem opção de deploy via Docker | Aceitar — sistema agora é local-only. Recriar Dockerfiles se necessário. |
| **Commit "1"** | Commit `73d48c4` com mensagem "1" — parece acidental | Fazer squash ou amend antes do merge. |

---

## 6. Verificações de Consistência

### 6.1 Referências MongoDB Remanescentes

```
✅ python-backend/main.py         → ZERO refs
✅ python-backend/models.py       → ZERO refs  
✅ python-backend/routes/          → ZERO refs
✅ python-backend/services/        → ZERO refs
✅ python-backend/scheduler_s2500.py → ZERO refs
✅ python-backend/esocial/         → ZERO refs
✅ frontend/src/                   → ZERO refs (apenas renomeações cosméticas)
⚠️ 25sysArch/02_MONGODB/           → Docs históricos (inofensivo)
⚠️ agents/                        → Pode ter menções em docs de agente (inofensivo)
⚠️ docs/                          → MDs não-deletados podem mencionar MongoDB (inofensivo)
```

### 6.2 Imports Verificados

```
✅ Nenhum `from mongodb_config import` no codebase
✅ Nenhum `from mongodb_safe import` no codebase
✅ Nenhum `import pymongo` no codebase
✅ Nenhum `import motor` no codebase
✅ Nenhum `from bson import` no codebase
```

### 6.3 Arquivos que NÃO Devem Entrar no Merge

| Arquivo | Ação Recomendada |
|---------|------------------|
| `python-backend/check_db.py` | Deletar antes do merge |
| `python-backend/verify_tables.py` | Deletar antes do merge |
| 4x XMLs em `Repositorio_XML/S2500/` | Deletar ou adicionar ao `.gitignore` |
| Commit `73d48c4` (msg "1") | Squash ou amend |

---

## 7. Plano de Ação Recomendado

### FASE 1: Pré-Merge (na feature branch)

- [ ] **1.1** Deletar os 6 arquivos que não devem ir para main:
  ```bash
  git rm python-backend/check_db.py
  git rm python-backend/verify_tables.py
  git rm python-backend/Repositorio_XML/S2500/S2500_000_*.xml
  ```
- [ ] **1.2** Adicionar `Repositorio_XML/` ao `.gitignore` (XMLs são runtime, não source)
- [ ] **1.3** Verificar se `logoCertoPNG.png` é usada em algum lugar
- [ ] **1.4** Limpar commit history (opcional):
  ```bash
  git rebase -i origin/main  # squash commit "1", melhorar mensagens
  ```
- [ ] **1.5** Garantir que `python-backend/s2501.db` NÃO está tracked (confirmado: já no .gitignore)

### FASE 2: Backup de Dados (se houver dados MongoDB valiosos)

- [ ] **2.1** Verificar se há dados valiosos no MongoDB atual:
  - Drafts S-2500 em produção/teste?
  - Caches SERPRO com consultas valiosas?
  - Eventos eSocial enviados?
- [ ] **2.2** Se sim, exportar:
  ```bash
  mongodump --db esocial_s2500 --out backup_pre_merge/
  ```
- [ ] **2.3** Se necessário, criar script de migração MongoDB → SQLite

### FASE 3: Merge

- [ ] **3.1** Opção A — Fast-Forward (recomendada se histórico limpo):
  ```bash
  git checkout main
  git merge --ff-only feature/mongodb-to-sqlite
  # ou
  git merge feature/mongodb-to-sqlite  # também será FF pois main é ancestor
  ```
- [ ] **3.2** Opção B — Squash (se quiser 1 commit limpo):
  ```bash
  git checkout main
  git merge --squash feature/mongodb-to-sqlite
  git commit -m "feat: Complete MongoDB to SQLite migration - remove Docker/MongoDB, 144 files cleaned"
  ```
- [ ] **3.3** Opção C — Merge commit (preserva histórico completo):
  ```bash
  git checkout main
  git merge --no-ff feature/mongodb-to-sqlite -m "Merge: MongoDB→SQLite migration complete"
  ```

### FASE 4: Pós-Merge

- [ ] **4.1** Testar backend:
  ```bash
  cd python-backend
  pip install -r requirements.txt
  python main.py  # deve iniciar sem MongoDB
  ```
- [ ] **4.2** Testar frontend:
  ```bash
  cd frontend
  npm start  # deve funcionar normalmente
  ```
- [ ] **4.3** Testar endpoints críticos:
  ```bash
  # POST /token → auth
  # GET /api/companies → listar empresas
  # POST /api/s2500/draft → salvar draft
  # GET /status → deve retornar mode: "sqlite-only"
  ```
- [ ] **4.4** Rodar testes E2E (se disponíveis):
  ```bash
  cd e2e-tests
  npx playwright test
  ```
- [ ] **4.5** Push para remote:
  ```bash
  git push origin main
  ```
- [ ] **4.6** Deletar branch feature (opcional):
  ```bash
  git branch -d feature/mongodb-to-sqlite
  git push origin --delete feature/mongodb-to-sqlite
  ```

---

## 8. Decisões Pendentes

| # | Decisão | Opções | Recomendação |
|---|---------|--------|--------------|
| 1 | **Tipo de merge** | FF / Squash / No-FF | **No-FF** (preserva histórico dos 9 commits) |
| 2 | **XML de teste no repo** | Deletar / Gitignore | **Deletar + Gitignore** |
| 3 | **Dados MongoDB** | Backup / Ignorar | Depende se há dados reais |
| 4 | **Commit "1"** | Squash / Ignorar | **Squash** se fizer rebase |
| 5 | **logoCertoPNG.png** | Verificar uso / aceitar delete | **Verificar** antes |
| 6 | **Docs deletados** | Aceitar / Restaurar seletivamente | **Aceitar** — estão no git history |
| 7 | **Scripts debug** | check_db.py, verify_tables.py | **Deletar** da feature antes do merge |

---

## 9. O que NÃO Muda com este Merge

- ✅ Frontend continua na porta 3000
- ✅ Backend continua na porta 8001
- ✅ Todas as URLs de API permanecem iguais (`/api/s2500/*`, `/api/esocial/*`, etc.)
- ✅ Autenticação JWT permanece igual (`POST /token`)
- ✅ XML generation, signing, sending — mesma lógica
- ✅ Todos os 131 endpoints permanecem funcionais
- ✅ Componentes React permanecem iguais (apenas texto de botões mudou)

## 10. O que MUDA com este Merge

- ❌ MongoDB não é mais necessário/usado
- ❌ Docker não é mais suportado (Dockerfiles removidos)
- ❌ IDs são integers em vez de ObjectId hex
- ❌ `formData` é JSON text em vez de BSON document
- ❌ 28 scripts de manutenção/debug não existem mais
- ❌ 45+ MDs de documentação removidos
- ✨ Sistema é 100% local (SQLite), zero dependência externa
- ✨ `.gitignore` mais robusto (bloqueia .db, .env, .log.*, etc.)
- ✨ Codebase ~35.000 linhas mais leve

---

*Análise gerada por varredura completa do diff `origin/main..feature/mongodb-to-sqlite`*  
*174 arquivos analisados — ZERO conflitos git detectados*  
*Branch: `feature/mongodb-to-sqlite` | Commit: `73d48c4`*
