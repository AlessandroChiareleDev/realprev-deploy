# MEGA PLANO: Migração SQLite → Supabase (PostgreSQL)

**Data**: 10/03/2026  
**Branch**: `feature/supabase-db-migration`  
**Baseline commit**: `fc7e228` (merge com main do Lobo)

---

## 1. INVENTÁRIO ATUAL DO BANCO SQLite (s2501.db)

### 1.1 Números
- **70 tabelas** no SQLite local (inclui `sqlite_sequence`)
- **69 tabelas reais** a migrar (exclui `sqlite_sequence` que é interna do SQLite)
- **Tamanho**: 1.39 MB (1.396.736 bytes)

### 1.2 Tabelas com dados (contagem pós-merge Lobo 10/03)

| Tabela | Rows | Grupo |
|--------|------|-------|
| cnae | 2584 | Lookup |
| taxa_selic_historico | 194 | Lookup |
| ResultCalc | 164 | S-2501 Cálculo |
| calc_tribs | 164 | S-2501 Cálculo |
| info_cr_contribs | 384 | S-2501 Cálculo |
| calcAuto100_correc_detalhes | 384 | Correção SELIC |
| calcAutoParc_correc_detalhes | 259 | Correção SELIC |
| s2500_ide_periodo | 187 | S-2500 Processo |
| fpas | 117 | Lookup |
| s2500_processos | 11 | S-2500 Processo |
| s2500_ide_empregador | 11 | S-2500 Processo |
| s2500_ide_evento | 11 | S-2500 Processo |
| s2500_ide_trab | 11 | S-2500 Processo |
| s2500_info_contr | 11 | S-2500 Processo |
| s2500_info_processo | 11 | S-2500 Processo |
| sqlite_sequence | 10 | SISTEMA (não migrar) |
| tabCRPrev | 39 | Lookup |
| calcAutoParc_correc | 35 | Correção SELIC |
| user_logs | 31 | Autenticação |
| calcAuto100_correc | 12 | Correção SELIC |
| tipo_depen | 11 | Lookup |
| ide_trabs | 8 | S-2501 Core |
| cod_receita_inss | 8 | Lookup |
| ide_empregadors | 7 | S-2501 Core |
| s2500_worker_cache | 7 | Cache |
| serpro_cache_cpf | 7 | Cache |
| serpro_cache_caepf | 6 | Cache |
| evt_cont_procs | 5 | S-2501 Core |
| ide_eventos | 5 | S-2501 Core |
| ide_procs | 5 | S-2501 Core |
| gilrat | 4 | Lookup |
| fae | 4 | Lookup |
| serpro_cache_simples | 4 | Cache |
| users | 3 | Autenticação |
| s2500_repos_web_service | 3 | S-2500 Envio |
| s2500_ide_estab | 3 | S-2500 Processo |
| ajuste_gilrat | 18 | S-2501 Cálculo |
| procuracoes_eletronicas | 2 | Certificados |
| info_crirfs | 2 | S-2501 IRRF |
| info_ir_complems | 2 | S-2501 IRRF |
| info_irs | 2 | S-2501 IRRF |
| certificados | 1 | Certificados |
| repos_web_service | 1 | S-2501 Envio |
| retorno_s5501 | 1 | S-2501 Retorno |
| ide_advs | 1 | S-2501 IRRF |
| info_rras | 1 | S-2501 IRRF |
| desp_proc_juds | 1 | S-2501 IRRF |
| s2500_remuneracao | 1 | S-2500 Processo |

### 1.3 Tabelas VAZIAS (0 rows — migrar estrutura, sem dados)

| Tabela | Grupo |
|--------|-------|
| benef_pens | S-2501 IRRF |
| cpf_consultas_extras | Cache |
| ded_depens | S-2501 IRRF |
| ded_susps | S-2501 IRRF |
| info_crirfs_p | Parcelamento IRRF |
| info_deps | S-2501 IRRF |
| info_irs_p | Parcelamento IRRF |
| info_proc_rets | S-2501 IRRF |
| info_valores | S-2501 IRRF |
| lanc_manu_correc | Correção SELIC |
| parcelamento | Parcelamento INSS |
| pen_alims | S-2501 IRRF |
| rend_isen0561s | S-2501 IRRF |
| retorno_s5501_contrib | S-2501 Retorno |
| retorno_s5501_irrf | S-2501 Retorno |
| retorno_s5501_tributos | S-2501 Retorno |
| s2500_abonos | S-2500 Processo |
| s2500_info_interm | S-2500 Processo |
| s2500_mud_categ_ativ | S-2500 Processo |
| s2500_observacoes | S-2500 Processo |
| s2500_unic_contr | S-2500 Processo |
| serpro_cache_cnpj | Cache |

---

## 2. SUPABASE — SITUAÇÃO ATUAL

### 2.1 Projeto
- **Nome**: RealizandoPrev
- **Ref**: `smvhgoxwlthlzksodqxf`
- **Região**: us-west-2 (Oregon)
- **PostgreSQL**: 17.6
- **Tier**: Free (paused 11/fev, resumed 09/mar/2026)

### 2.2 Conexão
- **Session Pooler** (IPv4): `postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres`
- **Direct** (IPv6 only — NÃO FUNCIONA no Windows): `aws-0-us-west-2.supabase.co:5432`

### 2.3 Schema Atual (LEGADO — será apagado)
- 53 tabelas do schema antigo (MongoDB era + tentativas anteriores)
- Dados desatualizados e incompatíveis com o models.py atual
- **Decisão**: DROP SCHEMA public CASCADE + recriar do zero

---

## 3. MAPEAMENTO DE TIPOS: SQLite → PostgreSQL

### 3.1 Tipos que o SQLAlchemy já abstrai (sem ação manual)

| SQLAlchemy | SQLite | PostgreSQL | Status |
|------------|--------|------------|--------|
| Integer (PK) | INTEGER AUTOINCREMENT | SERIAL | ✅ Automático |
| String | TEXT/VARCHAR | VARCHAR | ✅ Automático |
| String(N) | VARCHAR(N) | VARCHAR(N) | ✅ Automático |
| Text | TEXT | TEXT | ✅ Automático |
| Float | REAL | DOUBLE PRECISION | ✅ Automático |
| DECIMAL(P,S) | NUMERIC | NUMERIC(P,S) | ✅ Automático |
| Date | TEXT (ISO) | DATE | ✅ Automático |
| DateTime | TEXT (ISO) | TIMESTAMP | ✅ Automático |
| Boolean | INTEGER (0/1) | BOOLEAN (true/false) | ✅ Automático |
| ForeignKey | FK constraint | FK constraint | ✅ Automático |
| Index | INDEX | INDEX | ✅ Automático |
| Enum(RoleEnum) | VARCHAR | VARCHAR (já usa `Enum`) | ⚠️ Verificar |

### 3.2 Pontos de ATENÇÃO na migração de tipos

| Ponto | Arquivo | Descrição | Ação |
|-------|---------|-----------|------|
| **Enum(RoleEnum)** | models.py L353 | `Column(Enum(RoleEnum))` — SQLAlchemy cria TYPE no PG | Testar criação automática |
| **Boolean 0/1** | Dados SQLite | SQLite armazena Boolean como 0/1 | Script de migração deve converter |
| **DECIMAL defaults** | models.py | `default=Decimal("0.00")` — funciona em ambos | OK |
| **Date como String** | S-2500 models | Muitos campos `String(10)` com datas no formato "YYYY-MM-DD" | Manter como String (não são Date nativo) |
| **Column rename** | models.py L238 | `tplnsc = Column('tpInsc', Integer)` — nome Python ≠ nome DB | ✅ SQLAlchemy resolve |
| **autoincrement=True** | models.py | Usado em Cnae, Fpas, S2500Processo, etc. | PG usa SERIAL, funciona |

---

## 4. CÓDIGO QUE PRECISA MUDAR

### 4.1 Arquivo: `database.py` (CRÍTICO)

**Antes:**
```python
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 60}
)

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.close()
```

**Depois:**
```python
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

if SQLALCHEMY_DATABASE_URL.startswith("postgresql"):
    engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_size=5, max_overflow=10, pool_pre_ping=True)
else:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 60}
    )
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=30000")
        cursor.close()
```

**Mudanças:**
- Ler `DATABASE_URL` do `.env` (suportar ambos SQLite e PostgreSQL)
- Remover `check_same_thread` quando PostgreSQL (não existe no PG)
- Remover PRAGMAs quando PostgreSQL
- Adicionar pool_size para PG (Session Pooler do Supabase funciona melhor com pool)
- `pool_pre_ping=True` para detectar conexões mortas

### 4.2 Arquivo: `.env` (ADICIONAR)

```env
# Supabase PostgreSQL (Session Pooler)
DATABASE_URL=postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres

# Para voltar ao SQLite:
# DATABASE_URL=sqlite:///./s2501.db
```

### 4.3 Arquivo: `main.py` — Raw SQLite (6 ocorrências)

| Linha | Função | Uso SQLite direto | Ação |
|-------|--------|-------------------|------|
| 44-80 | `_ensure_columns()` | `sqlite3.connect` + ALTER TABLE | Condicionar: só executar se SQLite |
| 164-168 | `/health` | `sqlite3.connect` + SELECT 1 | Substituir por `SessionLocal()` + SELECT 1 via ORM |
| 184-250 | `/monitor/stats` | `sqlite3.connect` + múltiplos COUNT | Substituir por ORM queries |
| 220 | monitor_stats | `FROM ide_trab` (nome errado, deveria ser `ide_trabs`) | Corrigir junto |
| 224 | monitor_stats | `FROM calc_trib` (nome errado, deveria ser `calc_tribs`) | Corrigir junto |

### 4.4 Arquivo: `config.py` L49

```python
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./esocial.db')
```
Esta linha define um `DATABASE_URL` diferente do `database.py`. **Não é usada pelo engine** — mas deve ser alinhada para evitar confusão.

### 4.5 Arquivos que importam `database.py` (NÃO precisam mudar)

Estes usam `SessionLocal` e `get_db()` que são abstrações do SQLAlchemy — funcionam automaticamente com qualquer engine:

- `main.py` — `from database import SessionLocal, engine, Base`
- `scheduler_s2500.py` — `from database import SessionLocal`
- `seed_database.py` — usa `sqlite3.connect` diretamente (script seed, precisa adaptar)
- `create_admin_sqlite.py` — script standalone (manter como está)
- Scripts em `_testes/` e `_scripts_migracao/` — auxiliares, não afetam produção

### 4.6 Dependências Python

| Pacote | Status | Ação |
|--------|--------|------|
| `psycopg2-binary` | ✅ Já instalado no venv | Nenhuma |
| `sqlalchemy` | ✅ Já instalado | Nenhuma |
| `python-dotenv` | Verificar se já carrega `.env` | Confirmar no `main.py` |

---

## 5. PLANO DE EXECUÇÃO EM 5 FASES

### FASE 1: Limpar Supabase (DROP schema legado)
**Tempo**: ~2 min  
**Risco**: Baixo (dados antigos, sem uso)

1. Conectar no Supabase via psycopg2
2. `DROP SCHEMA public CASCADE`
3. `CREATE SCHEMA public`
4. `GRANT ALL ON SCHEMA public TO postgres`
5. `GRANT ALL ON SCHEMA public TO anon, authenticated, service_role` (roles do Supabase)
6. Verificar: 0 tabelas no schema public

### FASE 2: Criar schema no Supabase via SQLAlchemy
**Tempo**: ~5 min  
**Risco**: Médio (possíveis incompatibilidades de tipo)

1. Alterar `database.py` para suportar PostgreSQL (dual-mode)
2. Adicionar `DATABASE_URL` PostgreSQL no `.env`
3. Executar `Base.metadata.create_all(bind=engine)` apontando para Supabase
4. Verificar: 69 tabelas criadas no Supabase
5. Verificar tipos, constraints, indexes

**Pontos de atenção:**
- `Enum(RoleEnum)` vai criar um TYPE `roleenum` no PG
- `PrimaryKeyConstraint` compostas (ResultCalc, parcelamento, ajuste_gilrat) precisam funcionar
- `ForeignKeyConstraint` composta em `CalcAutoParcCorrec` (5 campos!)
- `Column('tpInsc', Integer)` com nome mapeado no IdeAdv 
- `Index` nomeados precisam ser únicos no PG (no SQLite podem repetir)

### FASE 3: Migrar dados SQLite → Supabase
**Tempo**: ~10 min  
**Risco**: Alto (integridade referencial, ordem de inserção)

**Ordem de inserção** (respeitar ForeignKeys):

```
NÍVEL 0 — Sem dependências:
  users, user_logs, fae, gilrat, cod_receita_inss, tabCRPrev, tipo_depen,
  cnae, fpas, taxa_selic_historico,
  serpro_cache_cnpj, serpro_cache_cpf, serpro_cache_simples, serpro_cache_caepf,
  cpf_consultas_extras

NÍVEL 1 — Depende do Nível 0:
  ide_empregadors (FK: fae.id, users.id)
  ide_procs (sem FK)
  ide_eventos (sem FK)
  s2500_processos (sem FK)

NÍVEL 2 — Depende do Nível 1:
  evt_cont_procs (FK: ide_empregadors, ide_procs, ide_eventos)
  certificados (sem FK obrigatória — cnpj é só index)
  s2500_ide_evento (FK: s2500_processos)
  s2500_ide_empregador (FK: s2500_processos)
  s2500_info_processo (FK: s2500_processos)
  s2500_ide_trab (FK: s2500_processos)

NÍVEL 3 — Depende do Nível 2:
  ide_trabs (FK: evt_cont_procs, ide_empregadors, users)
  procuracoes_eletronicas (FK: certificados)
  s2500_info_contr (FK: s2500_processos, s2500_ide_trab)
  s2500_repos_web_service (FK: s2500_processos)

NÍVEL 4 — Depende do Nível 3:
  calc_tribs (FK: ide_trabs)
  info_crirfs (FK: ide_trabs)
  info_ir_complems (FK: ide_trabs)
  ajuste_gilrat (FK: ide_trabs.cpfTrab)
  ResultCalc (FK: ide_trabs.cpfTrab)
  parcelamento (FK: ide_trabs.cpfTrab)
  repos_web_service (sem FK obrigatória)
  s2500_worker_cache (sem FK obrigatória)
  s2500_ide_periodo (FK: s2500_processos, s2500_info_contr)
  s2500_ide_estab (FK: s2500_info_contr)
  s2500_remuneracao (FK: s2500_info_contr)
  s2500_observacoes (FK: s2500_info_contr)
  s2500_mud_categ_ativ (FK: s2500_info_contr)
  s2500_unic_contr (FK: s2500_info_contr)

NÍVEL 5 — Depende do Nível 4:
  info_cr_contribs (FK: calc_tribs)
  info_irs (FK: info_crirfs)
  ded_depens (FK: info_crirfs)
  pen_alims (FK: info_crirfs)
  info_proc_rets (FK: info_crirfs)
  info_crirfs_p (FK: info_crirfs, ide_trabs)
  retorno_s5501 (FK: repos_web_service)
  s2500_abonos (FK: s2500_ide_estab)
  s2500_info_interm (FK: s2500_ide_periodo)
  calcAuto100_correc (FK: evt_cont_procs)
  calcAutoParc_correc (FK: ide_trabs, evt_cont_procs, parcelamento)
  lanc_manu_correc (FK: calc_tribs, info_cr_contribs, evt_cont_procs)

NÍVEL 6 — Depende do Nível 5:
  info_rras (FK: info_crirfs)
  info_valores (FK: info_proc_rets)
  info_irs_p (FK: info_irs, info_crirfs, ide_trabs)
  rend_isen0561s (FK: info_irs)
  retorno_s5501_tributos (FK: retorno_s5501)
  retorno_s5501_irrf (FK: retorno_s5501)
  calcAuto100_correc_detalhes (FK: calcAuto100_correc, calc_tribs, info_cr_contribs)
  calcAutoParc_correc_detalhes (FK: calcAutoParc_correc)

NÍVEL 7 — Depende do Nível 6:
  desp_proc_juds (FK: info_rras)
  ide_advs (FK: info_rras)
  ded_susps (FK: info_valores)
  retorno_s5501_contrib (FK: retorno_s5501_tributos)

NÍVEL 8 — Depende do Nível 7:
  benef_pens (FK: ded_susps)
```

**Estratégia de migração de dados:**
- Script Python que lê cada tabela do SQLite via `sqlite3.connect`
- Insere no PostgreSQL via `psycopg2` com batch inserts
- Reseta sequences (`SERIAL`) após inserção para evitar conflito de IDs
- Valida contagens: `COUNT(*)` SQLite == `COUNT(*)` PostgreSQL

**Boolean conversion:**
- SQLite armazena `0/1` → PostgreSQL espera `true/false`
- Na inserção, converter: `bool(value)` para colunas Boolean

### FASE 4: Adaptar código principal
**Tempo**: ~15 min  
**Risco**: Médio

1. **`database.py`**: implementar dual-mode (SQLite/PostgreSQL)
2. **`main.py` L44-80**: `_ensure_columns()` — condicionar para SQLite only
3. **`main.py` L164-168**: `/health` — usar ORM em vez de `sqlite3`
4. **`main.py` L184-250**: `/monitor/stats` — usar ORM queries
5. **`.env`**: trocar `DATABASE_URL` para PostgreSQL
6. **`config.py`**: alinhar `DATABASE_URL` default

### FASE 5: Validação e Testes
**Tempo**: ~20 min  
**Risco**: Baixo

1. Iniciar backend com `DATABASE_URL` apontando para Supabase
2. Testar login (users + JWT)
3. Testar listagem de empresas (ide_empregadors)
4. Testar listagem de funcionários (ide_trabs)
5. Testar cálculos S-2501 (calc_tribs, ResultCalc)
6. Testar processos S-2500 (s2500_processos)
7. Testar tabelas lookup (cnae, fpas, tabCRPrev)
8. Verificar schedulers (s2500, fpas_cnae)
9. Testar geração XML
10. Rodar frontend e verificar fluxo completo

---

## 6. RISCOS E MITIGAÇÕES

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Enum(RoleEnum) incompatível no PG | Create_all falha | Criar TYPE manualmente antes |
| ForeignKeyConstraint composta (5 campos) no CalcAutoParcCorrec | Create_all falha | Testar isolado, ajustar se necessário |
| Sequences desalinhadas após INSERT | IDs duplicados | `SELECT setval('seq', MAX(id))` após migração |
| Session Pooler timeout | Conexão cai em queries longas | `pool_pre_ping=True`, timeout adequado |
| Lobo comitar mais mudanças no banco durante migração | Conflito de dados | Comunicar via COMUNICACAO.md antes de começar |
| Certificados com `arquivo_path` local | Path não funciona em cloud | Manter path local, certificado fica no filesystem |
| `seed_database.py` usa sqlite3 direto | Seeds falham em PG | Adaptar script ou usar ORM |

---

## 7. PADRÃO DO LOBO (observado nos commits)

O Lobo trabalha de forma que afeta o banco assim:
- **Recria tabelas** inteiras (DROP + CREATE) quando o schema está errado
- **Faz updates diretos** via SQL no `s2501.db` (ex: 985 registros cnae corrigidos)
- **Comita o `.db` binário** no git (s2501.db mudou de 995KB → 1.39MB)
- **Cria MDs** documentando cada correção com ANTES/DEPOIS
- **Usa `json_extract`** com dados do cache SERPRO
- **Desativa schedulers** quando corrompem dados
- **Adiciona PRAGMAs** SQLite para performance (`busy_timeout=30000`)

**Implicação para migração:**
- O `.db` no git vai continuar existindo (backup/desenvolvimento local)
- O Lobo provavelmente vai precisar testar com Supabase também
- A transição precisa ser **dual-mode**: SQLite para dev local, PostgreSQL para produção
- O `seed_database.py` precisa funcionar em ambos
- A branch `feature/supabase-db-migration` deve ser mergada na main SÓ depois de tudo testado

---

## 8. CHECKLIST FINAL

### Antes de começar:
- [x] Merge origin/main com commit do Lobo (fc7e228)
- [x] Push da branch feature/supabase-db-migration
- [x] Inventário completo de 70 tabelas com contagens
- [x] Mapeamento de tipos SQLite → PostgreSQL
- [x] Identificação de 6 pontos de código SQLite-específico
- [x] Análise de 7 MDs do Lobo sobre padrões de banco

### Para executar:
- [ ] FASE 1: DROP schema legado no Supabase
- [ ] FASE 2: create_all() no Supabase (via SQLAlchemy)
- [ ] FASE 3: Script migração de dados (69 tabelas, 8 níveis de FK)
- [ ] FASE 4: Adaptar database.py, main.py, .env
- [ ] FASE 5: Testes funcionais completos
- [ ] FASE 6: Comunicar Lobo sobre dual-mode

---

## 9. O QUE NÃO MIGRAR

| Item | Motivo |
|------|--------|
| `sqlite_sequence` | Tabela interna SQLite, PG usa sequences nativas |
| Dados legado Supabase (53 tabelas) | Já decidido: DROP tudo |
| Scripts `_debug_xml/` | Lobo já removeu no commit fc7e228 |
| `_check_supabase.py`, `_compare_dbs.py`, `_list_tables.py` | Scripts temporários, deletar após migração |

---

*Plano criado em 10/03/2026 — Gabarito para execução da migração SQLite → Supabase*
