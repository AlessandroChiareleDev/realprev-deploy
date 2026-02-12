# 📋 CONTEXTO COMPLETO PARA MIGRAÇÃO MongoDB → SQLite

> **USO**: Cole este documento inteiro numa **nova janela do Copilot (contexto zerado)** para que ele tenha todo o contexto necessário para executar a migração.
>
> **Data**: 12 de Fevereiro de 2026  
> **Documento de referência**: `docs/PLANO_MIGRACAO_MONGODB_PARA_SQLITE.md`

---

## 🎯 MISSÃO

Migrar o sistema eSocial S-2500/S-2501 de **MongoDB + SQLite (híbrido)** para **SQLite-only**.  
Eliminar 100% do MongoDB. Nenhuma dependência MongoDB deve restar.

---

## 📌 DECISÕES JÁ TOMADAS (NÃO PERGUNTAR DE NOVO)

| # | Decisão | Resposta Final |
|---|---------|---------------|
| D1 | Dados existentes no MongoDB | **Não migrar. Começar banco limpo.** FASE 2 do plano é PULADA. |
| D2 | Onde criar tabelas novas | **Direto no `s2501.db`** existente |
| D3 | Como guardar formData S-2500 | **JSON Text** numa coluna (não tabelas relacionais) |
| D4 | Branch de trabalho | **`feature/mongodb-to-sqlite`** criada a partir da `main` |
| D5 | Renomear banco | **NÃO. Manter `s2501.db`** |
| D6 | Scheduler S-2500 | **SIM, precisa funcionar 100%** — migrar `esocial_events` |
| D7 | Ordem de execução | **Etapa por etapa** com teste entre cada uma |
| D8 | Frontend | **Verificar se precisa mudar** (IDs mudaram de ObjectId para Integer) |
| D9 | Onde colocar novos modelos | **No `models.py` existente** (tudo num lugar só) |
| D10 | TTL dos caches | **Na leitura + cleanup periódico** (ambos) |
| D11 | IDs dos drafts | **Integer novo + coluna `mongo_id` de backup** |
| D12 | Async → Sync | **Converter para sync** (SQLite é rápido, bloqueio desprezível) |

---

## 🏗️ ESTRUTURA DO PROJETO

```
python-backend/             ← Backend FastAPI
├── main.py                 ← 7.481 linhas, 98 endpoints (ARQUIVO PRINCIPAL)
├── database.py             ← Config SQLite (s2501.db, WAL mode)
├── models.py               ← 42 classes SQLAlchemy (ADICIONAR 8 NOVAS AQUI)
├── mongodb_config.py       ← ❌ DELETAR após migração
├── mongodb_safe.py         ← ❌ DELETAR após migração
├── create_admin_user_mongodb.py ← ❌ DELETAR após migração
├── scheduler_s2500.py      ← Converter PyMongo → SQLAlchemy
├── s2501.db                ← Banco SQLite (42 tabelas, manter intacto)
├── routes/
│   └── consulta_extra.py   ← Converter Motor async → SQLAlchemy sync
├── services/
│   ├── serpro_service.py   ← Remover classe SerproCacheService (manter rest)
│   └── caepf_simples_service.py ← Converter Motor async → SQLAlchemy sync
└── requirements.txt        ← Remover motor, pymongo

frontend/                   ← React 18 + Vite + MUI
├── src/
│   └── components/wizard/  ← Steps do Wizard S-2500 (verificar draft_id)
```

---

## 📦 MONGODB → SQLITE: Mapeamento de Collections

### 7 Collections MongoDB → 8 Tabelas SQLite Novas

| MongoDB Collection | Nova Tabela SQLite | Chave | Dados JSON |
|---|---|---|---|
| `s2500_drafts` | `s2500_drafts` | `id` (Integer) | `form_data` (Text JSON) |
| `serpro_cache` | `serpro_cache_cnpj` | `cnpj` (unique) | `data` (Text JSON) |
| `serpro_cpf_cache` | `serpro_cache_cpf` | `cpf` (unique) | `data` (Text JSON) |
| `serpro_simples_cache` | `serpro_cache_simples` | `cnpj` (unique) | `data` (Text JSON) |
| `serpro_caepf_cache` | `serpro_cache_caepf` | `cpf` (unique) | `data` (Text JSON) |
| `s2500_worker_cache` | `s2500_worker_cache` | `(cpf, company_id)` unique | `worker_data` (Text JSON) |
| `cpf_consultas_extras` | `cpf_consultas_extras` | `cpf` (unique) | `caepf`, `simples_nacional` (JSON) |
| `esocial_events` | `esocial_events` | `event_id` (unique) | `ocorrencias`, `retorno_completo` (JSON) |

---

## 🔧 8 MODELOS SQLALCHEMY PARA ADICIONAR NO `models.py`

```python
# ===================================================================
# MODELOS MIGRADOS DO MONGODB (Migração MongoDB → SQLite)
# ===================================================================

class S2500Draft(Base):
    """Rascunhos/Eventos S-2500 (migrado do MongoDB s2500_drafts)"""
    __tablename__ = "s2500_drafts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mongo_id = Column(String(50), nullable=True, unique=True)
    form_data = Column(Text, nullable=False)  # JSON completo do wizard
    cpf_trab = Column(String(11), index=True)
    nm_trab = Column(String(200))
    nr_proc_trab = Column(String(50), index=True)
    nr_insc = Column(String(14), index=True)
    status = Column(String(20), default="draft", index=True)
    xml_gerado = Column(Text, nullable=True)
    xml_assinado = Column(Text, nullable=True)
    xml_retorno = Column(Text, nullable=True)
    protocolo = Column(String(200), nullable=True)
    nr_recibo = Column(String(200), nullable=True)
    ocorrencias = Column(Text, nullable=True)
    retorno_completo = Column(Text, nullable=True)
    username = Column(String(100), index=True)
    company_id = Column(String(100), nullable=True, index=True)
    employee_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SerproCacheCNPJ(Base):
    """Cache SERPRO CNPJ (migrado do MongoDB serpro_cache)"""
    __tablename__ = "serpro_cache_cnpj"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)
    source = Column(String(50), default="SERPRO_API")


class SerproCacheCPF(Base):
    """Cache SERPRO CPF (migrado do MongoDB serpro_cpf_cache)"""
    __tablename__ = "serpro_cache_cpf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)


class SerproCacheSimples(Base):
    """Cache SERPRO Simples Nacional (migrado do MongoDB serpro_simples_cache)"""
    __tablename__ = "serpro_cache_simples"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)


class SerproCacheCAEPF(Base):
    """Cache SERPRO CAEPF (migrado do MongoDB serpro_caepf_cache)"""
    __tablename__ = "serpro_cache_caepf"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    data = Column(Text, nullable=False)
    cached_at = Column(DateTime, nullable=False)
    cached_by = Column(String(100), nullable=True)


class S2500WorkerCache(Base):
    """Cache workers S-2500 → S-2501 (migrado do MongoDB s2500_worker_cache)"""
    __tablename__ = "s2500_worker_cache"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), nullable=False, index=True)
    company_id = Column(String(100), nullable=True, index=True)
    nr_proc_trab = Column(String(50), nullable=True, index=True)
    nm_trab = Column(String(200), nullable=True)
    dt_nascto = Column(String(10), nullable=True)
    nr_insc = Column(String(14), nullable=True)
    worker_data = Column(Text, nullable=True)
    cached_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=True)
    source = Column(String(50), nullable=True)
    __table_args__ = (UniqueConstraint('cpf', 'company_id', name='uq_cpf_company'),)


class CPFConsultaExtra(Base):
    """Cache consultas extras CAEPF+Simples (migrado do MongoDB cpf_consultas_extras)"""
    __tablename__ = "cpf_consultas_extras"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    caepf = Column(Text, nullable=True)
    simples_nacional = Column(Text, nullable=True)
    consultado_em = Column(DateTime, nullable=True)
    cache_valido_ate = Column(DateTime, nullable=True)


class EsocialEvent(Base):
    """Eventos S-2500 enviados ao eSocial (migrado do MongoDB esocial_events)"""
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
    ocorrencias = Column(Text, nullable=True)
    retorno_completo = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
```

---

## 🔀 PADRÃO DE CONVERSÃO MongoDB → SQLAlchemy

```
MongoDB                              →  SQLAlchemy
─────────────────────────────────────────────────────
collection.find(query)               →  db.query(Model).filter(...)
collection.find_one(query)           →  db.query(Model).filter(...).first()
collection.insert_one(doc)           →  db.add(Model(**data)); db.commit()
collection.update_one(q, {"$set":d}) →  db.query(M).filter(...).update(d); db.commit()
collection.delete_one(query)         →  db.query(Model).filter(...).delete(); db.commit()
collection.count_documents(query)    →  db.query(Model).filter(...).count()
.sort("field", -1)                   →  .order_by(Model.field.desc())
ObjectId(draft_id)                   →  int(draft_id)
str(doc["_id"])                      →  str(draft.id)
```

---

## 📍 27 PONTOS DE ALTERAÇÃO NO main.py

### GRUPO A: Startup/Shutdown/Status (4 pontos)
- **Linhas 38-137**: REMOVER bloco auto-start MongoDB inteiro (~100 linhas)
- **Linhas 178-179**: REMOVER `from mongodb_config import startup_mongodb, shutdown_mongodb`
- **Linhas 183-199**: SIMPLIFICAR `startup_event()` → remover MongoDB
- **Linhas 148-165**: ATUALIZAR `/status` → remover check MongoDB

### GRUPO B: 10 Endpoints S-2500 Drafts (linhas ~2785-4135)
Todos usam `from mongodb_config import get_sync_db` + `mongo_db = get_sync_db()` + `mongo_db.s2500_drafts`

| # | Endpoint | Linha | Collection |
|---|----------|-------|-----------|
| 1 | `GET /api/s2500/drafts` | ~2785 | s2500_drafts |
| 2 | `POST /api/s2500/draft` | ~2833 | s2500_drafts + s2500_worker_cache |
| 3 | `GET /api/s2500/draft/{id}` | ~2994 | s2500_drafts |
| 4 | `DELETE /api/s2500/draft/{id}` | ~3032 | s2500_drafts |
| 5 | `POST /api/s2500/reset-status/{id}` | ~3077 | s2500_drafts |
| 6 | `POST /api/s2500/generate/{id}` | ~3151 | s2500_drafts |
| 7 | `POST /api/s2500/sign/{id}` | ~3237 | s2500_drafts |
| 8 | `POST /api/s2500/send/{id}` | ~3543 | s2500_drafts |
| 9 | `GET /api/s2500/consultar/{id}` | ~3897 | s2500_drafts |
| 10 | `POST /api/s2500/baixar-retorno/{id}` | ~4059 | s2500_drafts |

### GRUPO C: 3 Endpoints Cache Worker (linhas ~4310-4458)
| 11 | `GET /api/s2500/cache/{cpf}` | ~4310 | s2500_worker_cache |
| 12 | `GET /api/s2500/cache` | ~4393 | s2500_worker_cache |
| 13 | `DELETE /api/s2500/cache/{cpf}` | ~4444 | s2500_worker_cache |

### GRUPO D: 4 Endpoints SERPRO Cache (linhas ~4483-4872)
| 14 | `GET /api/serpro/cpf/{cpf}` | ~4483 | serpro_cpf_cache |
| 15 | `GET /api/serpro/cnpj/{cnpj}` | ~4555 | serpro_cache |
| 16 | `GET /api/serpro/simples/{cnpj}` | ~4654 | serpro_simples_cache |
| 17 | `GET /api/serpro/caepf/{cpf}` | ~4802 | serpro_caepf_cache |

### GRUPO E: Uso Indireto
| 18 | Cache Simples no save empresa | ~695 | serpro_simples_cache |

---

## 📍 OUTROS ARQUIVOS QUE MUDAM

### `scheduler_s2500.py` (~350 linhas)
```
ANTES: from mongodb_config import get_database → db['esocial_events']
DEPOIS: from database import SessionLocal → db.query(EsocialEvent)
```

### `services/caepf_simples_service.py` (~420 linhas)
```
ANTES: Motor async → self.collection = db["cpf_consultas_extras"] → await find_one/update_one
DEPOIS: SQLAlchemy sync → self.db.query(CPFConsultaExtra).filter_by()
```

### `routes/consulta_extra.py` (~170 linhas)
```
ANTES: from mongodb_config import get_async_db → async def → await service.method()
DEPOIS: from database import get_db → def → service.method() (sync)
```

### `services/serpro_service.py` (~510 linhas)
```
REMOVER: Classe SerproCacheService (usa mongo_db.serpro_cache)
MANTER: Classes SerpoCNPJService, SerpoCPFService, SerproSimplesCAEPFService (chamam API SERPRO)
```

---

## 📍 ARQUIVOS PARA DELETAR (após migração completa)
1. `python-backend/mongodb_config.py`
2. `python-backend/mongodb_safe.py`
3. `python-backend/create_admin_user_mongodb.py`

---

## ⚡ CHECKLIST DE EXECUÇÃO (etapa por etapa)

### ETAPA 1: Setup
- [ ] `git checkout main`
- [ ] `git checkout -b feature/mongodb-to-sqlite`
- [ ] Backup: `cp s2501.db s2501_BACKUP.db`

### ETAPA 2: Modelos (models.py)
- [ ] Adicionar 8 classes novas no final do `models.py`
- [ ] Rodar `Base.metadata.create_all(engine)` para criar tabelas
- [ ] Verificar com `sqlite3 s2501.db ".tables"`

### ETAPA 3: Startup/Shutdown (main.py)
- [ ] Remover bloco auto-start MongoDB (linhas 38-137)
- [ ] Remover imports mongodb_config no startup
- [ ] Simplificar startup_event() e shutdown_event()
- [ ] Atualizar endpoint /status
- [ ] TESTAR: backend inicia sem MongoDB

### ETAPA 4: Endpoints S-2500 Drafts (main.py)
- [ ] Converter cada um dos 10 endpoints (GET/POST/DELETE/etc)
- [ ] Ajustar serialização: json.dumps(formData) no save, json.loads no read
- [ ] IDs: str(draft.id) no response, int(draft_id) no input
- [ ] TESTAR: criar draft → gerar XML → assinar → enviar

### ETAPA 5: Cache Worker (main.py)
- [ ] Converter 3 endpoints de cache
- [ ] TESTAR: cache workers funciona

### ETAPA 6: SERPRO Cache (main.py)
- [ ] Converter 4 endpoints SERPRO
- [ ] Cache TTL: verificar expiração na leitura (90 dias)
- [ ] TESTAR: consulta SERPRO com cache

### ETAPA 7: Simples Nacional no Save Company (main.py)
- [ ] Converter bloco ~linha 695

### ETAPA 8: Consulta Extra (2 arquivos)
- [ ] Converter caepf_simples_service.py (async → sync)
- [ ] Converter consulta_extra.py (async → sync)
- [ ] TESTAR: /api/consulta-extra/{cpf}

### ETAPA 9: Scheduler (scheduler_s2500.py)
- [ ] Converter PyMongo → SQLAlchemy
- [ ] TESTAR: scheduler roda

### ETAPA 10: Limpeza
- [ ] Deletar mongodb_config.py, mongodb_safe.py, create_admin_user_mongodb.py
- [ ] Remover SerproCacheService de serpro_service.py
- [ ] Remover imports motor/pymongo
- [ ] Atualizar requirements.txt
- [ ] TESTAR FINAL: todos 98 endpoints sem MongoDB

---

## ⚠️ CUIDADOS IMPORTANTES

1. **NÃO ALTERAR** as 42 tabelas SQLite existentes
2. **NÃO MIGRAR dados** — começar com banco limpo
3. **MANTER `str(draft.id)`** nas respostas para compatibilidade com frontend
4. **IDs**: Frontend usa draft_id como string → `str(draft.id)` resolve
5. **formData**: Sempre `json.dumps()` ao salvar, `json.loads()` ao ler
6. **Cache TTL**: Verificar `(datetime.utcnow() - cached_at).days < 90` na leitura
7. **Testar cada etapa** antes de ir para a próxima
8. **Rollback**: branch `main` original continua intacta

---

## 📚 ARQUIVOS DE REFERÊNCIA

| Arquivo | O que contém |
|---------|-------------|
| `docs/PLANO_MIGRACAO_MONGODB_PARA_SQLITE.md` | Plano detalhado completo (1800+ linhas) |
| `docs/ANALISE_XSD_S2500_COMPLETA.md` | Estrutura XML S-2500 |
| `docs/CAMPOS_S2500_COMPLETO.md` | Todos campos S-2500 |
| `docs/CAMPOS_S2501_COMPLETO.md` | Todos campos S-2501 |
| `e2e-tests/DADOS_TESTE.md` | Dados válidos para teste |

---

*Documento de contexto gerado em 12/02/2026 para uso em nova sessão Copilot*
