"""
FASE 3 v3: Migrar dados SQLite → Supabase PostgreSQL
- Boolean casting (0/1 → False/True)
- FK checks disabled during migration (session_replication_role = 'replica')
- Clean DROP+CREATE before migration
"""
import sys
import os
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import psycopg2
import psycopg2.extras

SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2501.db")
SUPABASE_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"

print("=== FASE 3 v3: MIGRAR DADOS SQLite → Supabase PostgreSQL ===\n")

# Step 1: DROP and recreate schema
print("--- Step 1: Limpando schema ---")
pg_conn = psycopg2.connect(SUPABASE_URL)
pg_conn.autocommit = True
pg_cur = pg_conn.cursor()
pg_cur.execute("DROP SCHEMA public CASCADE")
pg_cur.execute("CREATE SCHEMA public")
pg_cur.execute("GRANT ALL ON SCHEMA public TO postgres")
pg_cur.execute("GRANT ALL ON SCHEMA public TO anon")
pg_cur.execute("GRANT ALL ON SCHEMA public TO authenticated")
pg_cur.execute("GRANT ALL ON SCHEMA public TO service_role")
pg_conn.autocommit = False
print("Schema limpo.")
pg_conn.close()

# Step 2: Recreate tables
print("--- Step 2: Recriando tabelas ---")
from sqlalchemy import create_engine, inspect
import database
import models

engine_pg = create_engine(SUPABASE_URL, echo=False)
database.Base.metadata.create_all(bind=engine_pg)

inspector = inspect(engine_pg)
pg_table_list = sorted(inspector.get_table_names(schema='public'))
print(f"Tabelas criadas: {len(pg_table_list)}")
engine_pg.dispose()

# Step 3: Migrate with FK checks disabled
print("\n--- Step 3: Migrando dados (FK checks desabilitados) ---\n")

sqlite_conn = sqlite3.connect(SQLITE_PATH)
pg_conn = psycopg2.connect(SUPABASE_URL)
pg_cur = pg_conn.cursor()

# DISABLE FK CHECKS! This allows inserting orphaned references
pg_cur.execute("SET session_replication_role = 'replica'")
pg_conn.commit()
print("FK checks DESABILITADOS (session_replication_role = replica)\n")

def get_pg_column_info(table_name):
    """Returns dict of {col_name: data_type}"""
    pg_cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema='public' AND table_name=%s 
        ORDER BY ordinal_position
    """, (table_name,))
    return {row[0]: row[1] for row in pg_cur.fetchall()}

def migrate_table(table_name):
    """Migrate one table with type conversions"""
    sqlite_cur = sqlite_conn.cursor()
    
    # Find matching SQLite table (case-insensitive)
    sqlite_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND LOWER(name)=LOWER(?)", (table_name,))
    result = sqlite_cur.fetchone()
    if not result:
        print(f"  {table_name}: não existe no SQLite")
        return 0
    
    sq_table = result[0]
    
    # Count
    sqlite_cur.execute(f'SELECT COUNT(*) FROM "{sq_table}"')
    total = sqlite_cur.fetchone()[0]
    if total == 0:
        print(f"  {table_name}: 0 rows (skip)")
        return 0
    
    # PG columns + types
    pg_info = get_pg_column_info(table_name)
    
    # SQLite columns
    sqlite_cur.execute(f'PRAGMA table_info("{sq_table}")')
    sq_cols = [row[1] for row in sqlite_cur.fetchall()]
    
    # Match columns
    common = []
    for pg_col, pg_type in pg_info.items():
        matched = None
        if pg_col in sq_cols:
            matched = pg_col
        else:
            for sc in sq_cols:
                if sc.lower() == pg_col.lower():
                    matched = sc
                    break
        if matched:
            common.append((matched, pg_col, pg_type))
    
    if not common:
        print(f"  {table_name}: NO matching columns!")
        return 0
    
    sq_names = [c[0] for c in common]
    pg_names = [c[1] for c in common]
    pg_types = [c[2] for c in common]
    
    bool_idx = [i for i, t in enumerate(pg_types) if t == 'boolean']
    
    # Read data
    cols_sql = ', '.join(f'"{c}"' for c in sq_names)
    sqlite_cur.execute(f'SELECT {cols_sql} FROM "{sq_table}"')
    rows = sqlite_cur.fetchall()
    
    # Convert
    converted = []
    for row in rows:
        vals = list(row)
        for i in bool_idx:
            if vals[i] is not None:
                vals[i] = bool(vals[i])
        for i, v in enumerate(vals):
            if isinstance(v, bytes):
                try:
                    vals[i] = v.decode('utf-8')
                except:
                    pass
        converted.append(tuple(vals))
    
    # Insert
    pg_cols_sql = ', '.join(f'"{c}"' for c in pg_names)
    phs = ', '.join(['%s'] * len(pg_names))
    sql = f'INSERT INTO "{table_name}" ({pg_cols_sql}) VALUES ({phs}) ON CONFLICT DO NOTHING'
    
    try:
        psycopg2.extras.execute_batch(pg_cur, sql, converted, page_size=200)
        pg_conn.commit()
        
        # Verify
        pg_cur.execute(f'SELECT COUNT(*) FROM "{table_name}"')
        pg_count = pg_cur.fetchone()[0]
        
        status = "✓" if pg_count == total else f"⚠ ({pg_count}/{total})"
        print(f"  {table_name}: {total} rows {status}")
        
        # Reset sequences
        pg_cur.execute(f"""
            SELECT column_name, column_default FROM information_schema.columns
            WHERE table_schema='public' AND table_name=%s 
            AND column_default LIKE 'nextval%%'
        """, (table_name,))
        seqs = pg_cur.fetchall()
        for col_name, col_default in seqs:
            seq = col_default.split("'")[1]
            pg_cur.execute(f'SELECT COALESCE(MAX("{col_name}"), 0) FROM "{table_name}"')
            mx = pg_cur.fetchone()[0]
            if mx and mx > 0:
                pg_cur.execute(f"SELECT setval('{seq}', {mx})")
        pg_conn.commit()
        
        return pg_count
    except Exception as e:
        pg_conn.rollback()
        # Re-disable FK (rollback resets session vars)
        pg_cur.execute("SET session_replication_role = 'replica'")
        pg_conn.commit()
        err = str(e).split('\n')[0]
        print(f"  {table_name}: ERRO - {err}")
        return -1

# Migration order
ORDER = [
    # Nível 0
    'cnae', 'fpas', 'gilrat', 'fae', 'cod_receita_inss', 'tabCRPrev',
    'tipo_depen', 'taxa_selic_historico',
    'serpro_cache_cnpj', 'serpro_cache_cpf', 'serpro_cache_simples', 'serpro_cache_caepf',
    's2500_worker_cache', 'cpf_consultas_extras', 'lanc_manu_correc',
    'users', 'certificados',
    # Nível 1
    'user_logs', 'procuracoes_eletronicas', 'ide_empregadors',
    # Nível 2
    'ide_eventos', 'ide_procs', 's2500_processos',
    # Nível 3
    'evt_cont_procs',
    's2500_ide_evento', 's2500_ide_empregador', 's2500_info_processo',
    'repos_web_service', 's2500_repos_web_service',
    # Nível 4
    'ide_trabs', 's2500_ide_trab',
    # Nível 5
    'calc_tribs', 'info_crirfs', 'info_crirfs_p', 'info_ir_complems',
    'info_valores', 'info_proc_rets',
    'ajuste_gilrat', 'ResultCalc', 'parcelamento',
    's2500_info_contr',
    # Nível 6
    'info_cr_contribs', 'info_irs', 'info_irs_p', 'info_rras',
    'ded_susps', 'benef_pens', 'info_deps',
    # Nível 7
    'pen_alims', 'ded_depens', 'rend_isen0561s',
    'desp_proc_juds', 'ide_advs',
    # S2500
    's2500_remuneracao', 's2500_ide_estab', 's2500_observacoes',
    's2500_mud_categ_ativ', 's2500_unic_contr', 's2500_abonos',
    's2500_info_interm', 's2500_ide_periodo',
    # Retorno/Correção
    'retorno_s5501', 'retorno_s5501_tributos',
    'retorno_s5501_contrib', 'retorno_s5501_irrf',
    'calcAuto100_correc', 'calcAuto100_correc_detalhes',
    'calcAutoParc_correc', 'calcAutoParc_correc_detalhes',
]

ok = 0
err = 0
for t in ORDER:
    r = migrate_table(t)
    if r > 0:
        ok += r
    elif r < 0:
        err += 1

# Re-enable FK checks
pg_cur.execute("SET session_replication_role = 'origin'")
pg_conn.commit()
print("\nFK checks RE-HABILITADOS")

# Check unmigrated
sqlite_cur2 = sqlite_conn.cursor()
sqlite_cur2.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence'")
all_sq = {r[0].lower() for r in sqlite_cur2.fetchall()}
migrated = {t.lower() for t in ORDER}
missed = all_sq - migrated
if missed:
    print(f"\n--- Tabelas SQLite não migradas: ---")
    for t in sorted(missed):
        sqlite_cur2.execute(f'SELECT COUNT(*) FROM "{t}"')
        print(f"  - {t}: {sqlite_cur2.fetchone()[0]} rows")

print(f"\n=== FASE 3 CONCLUÍDA ===")
print(f"Total rows: {ok}")
print(f"Erros: {err}")

sqlite_conn.close()
pg_conn.close()
