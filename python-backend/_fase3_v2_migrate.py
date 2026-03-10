"""
FASE 3 v2: Migrar dados SQLite → Supabase PostgreSQL
Corrigido: boolean casting (0/1 → False/True), DECIMAL precision, varchar lengths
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

print("=== FASE 3 v2: MIGRAR DADOS SQLite → Supabase PostgreSQL ===\n")

# Step 1: DROP and recreate schema (clean start)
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
print("Schema limpo.\n")
pg_conn.close()

# Step 2: Recreate tables via SQLAlchemy
print("--- Step 2: Recriando tabelas ---")
from sqlalchemy import create_engine, inspect
import database
import models

engine_pg = create_engine(SUPABASE_URL, echo=False)
database.Base.metadata.create_all(bind=engine_pg)

inspector = inspect(engine_pg)
pg_table_names = inspector.get_table_names(schema='public')
print(f"Tabelas criadas: {len(pg_table_names)}\n")
engine_pg.dispose()

# Step 3: Migrate data
print("--- Step 3: Migrando dados ---\n")

sqlite_conn = sqlite3.connect(SQLITE_PATH)
sqlite_conn.row_factory = sqlite3.Row

pg_conn = psycopg2.connect(SUPABASE_URL)

# Get PG table info (columns + types)
def get_pg_column_info(pg_cur, table_name):
    """Returns dict of {col_name: data_type}"""
    pg_cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema='public' AND table_name=%s 
        ORDER BY ordinal_position
    """, (table_name,))
    return {row[0]: row[1] for row in pg_cur.fetchall()}

def migrate_table(sqlite_conn, pg_conn, table_name):
    """Migrate a single table with type conversions"""
    sqlite_cur = sqlite_conn.cursor()
    pg_cur = pg_conn.cursor()
    
    # Check if table exists in SQLite
    sqlite_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND LOWER(name)=LOWER(?)", (table_name,))
    result = sqlite_cur.fetchone()
    if not result:
        print(f"  {table_name}: não existe no SQLite (nova tabela)")
        return 0
    
    sqlite_table_name = result[0]
    
    # Count
    sqlite_cur.execute(f'SELECT COUNT(*) FROM "{sqlite_table_name}"')
    row_count = sqlite_cur.fetchone()[0]
    if row_count == 0:
        print(f"  {table_name}: 0 rows (skip)")
        return 0
    
    # Get PG columns and types
    pg_col_info = get_pg_column_info(pg_cur, table_name)
    
    # Get SQLite columns
    sqlite_cur.execute(f'PRAGMA table_info("{sqlite_table_name}")')
    sqlite_columns = {row[1]: row[1] for row in sqlite_cur.fetchall()}
    
    # Match columns (case-sensitive first, then insensitive)
    common = []
    for pg_col, pg_type in pg_col_info.items():
        if pg_col in sqlite_columns:
            common.append((sqlite_columns[pg_col], pg_col, pg_type))
        else:
            for sq_col in sqlite_columns:
                if sq_col.lower() == pg_col.lower():
                    common.append((sq_col, pg_col, pg_type))
                    break
    
    if not common:
        print(f"  {table_name}: NO common columns!")
        return 0
    
    sq_cols = [c[0] for c in common]
    pg_cols = [c[1] for c in common]
    pg_types = [c[2] for c in common]
    
    # Boolean column indices
    bool_indices = [i for i, t in enumerate(pg_types) if t == 'boolean']
    
    # Read data
    cols_str = ', '.join(f'"{c}"' for c in sq_cols)
    sqlite_cur.execute(f'SELECT {cols_str} FROM "{sqlite_table_name}"')
    rows = sqlite_cur.fetchall()
    
    # Convert rows
    converted = []
    for row in rows:
        new_row = list(row)
        for i in bool_indices:
            val = new_row[i]
            if val is not None:
                new_row[i] = bool(val)
        # Handle bytes
        for i, val in enumerate(new_row):
            if isinstance(val, bytes):
                try:
                    new_row[i] = val.decode('utf-8')
                except:
                    pass
        converted.append(tuple(new_row))
    
    # Insert
    pg_cols_str = ', '.join(f'"{c}"' for c in pg_cols)
    placeholders = ', '.join(['%s'] * len(pg_cols))
    insert_sql = f'INSERT INTO "{table_name}" ({pg_cols_str}) VALUES ({placeholders}) ON CONFLICT DO NOTHING'
    
    try:
        psycopg2.extras.execute_batch(pg_cur, insert_sql, converted, page_size=100)
        pg_conn.commit()
        
        # Verify
        pg_cur.execute(f'SELECT COUNT(*) FROM "{table_name}"')
        pg_count = pg_cur.fetchone()[0]
        
        status = "✓" if pg_count == row_count else f"⚠ ({pg_count}/{row_count})"
        print(f"  {table_name}: {row_count} rows {status}")
        
        # Reset sequences
        pg_cur.execute(f"""
            SELECT column_name, column_default FROM information_schema.columns
            WHERE table_schema='public' AND table_name=%s 
            AND column_default LIKE 'nextval%%'
        """, (table_name,))
        for col_name, col_default in pg_cur.fetchall():
            seq_name = col_default.split("'")[1]
            pg_cur.execute(f'SELECT COALESCE(MAX("{col_name}"), 0) FROM "{table_name}"')
            max_val = pg_cur.fetchone()[0]
            if max_val and max_val > 0:
                pg_cur.execute(f"SELECT setval('{seq_name}', {max_val})")
        pg_conn.commit()
        
        return pg_count
    except Exception as e:
        pg_conn.rollback()
        err_msg = str(e).split('\n')[0]
        print(f"  {table_name}: ERRO - {err_msg}")
        return -1

# Migration order (FK dependency order)
MIGRATION_ORDER = [
    # Nível 0: Sem dependências
    'cnae', 'fpas', 'gilrat', 'fae', 'cod_receita_inss', 'tabCRPrev',
    'tipo_depen', 'taxa_selic_historico',
    'serpro_cache_cnpj', 'serpro_cache_cpf', 'serpro_cache_simples', 'serpro_cache_caepf',
    's2500_worker_cache', 'cpf_consultas_extras', 'lanc_manu_correc',
    'users',
    'certificados',
    
    # Nível 1: Dependem de users/certificados
    'user_logs',
    'procuracoes_eletronicas',
    'ide_empregadors',
    
    # Nível 2
    'ide_eventos', 'ide_procs',
    's2500_processos',
    
    # Nível 3
    'evt_cont_procs',
    's2500_ide_evento', 's2500_ide_empregador', 's2500_info_processo',
    'repos_web_service', 's2500_repos_web_service',
    
    # Nível 4
    'ide_trabs',
    's2500_ide_trab',
    
    # Nível 5  
    'calc_tribs',
    'info_crirfs', 'info_crirfs_p',
    'info_ir_complems',
    'info_valores', 'info_proc_rets',
    'ajuste_gilrat', 'ResultCalc', 'parcelamento',
    's2500_info_contr',
    
    # Nível 6
    'info_cr_contribs',
    'info_irs', 'info_irs_p',
    'info_rras',
    'ded_susps', 'benef_pens', 'info_deps',
    
    # Nível 7
    'pen_alims', 'ded_depens', 'rend_isen0561s',
    'desp_proc_juds', 'ide_advs',
    
    # S2500 sub-tabelas
    's2500_remuneracao', 's2500_ide_estab', 's2500_observacoes',
    's2500_mud_categ_ativ', 's2500_unic_contr', 's2500_abonos',
    's2500_info_interm', 's2500_ide_periodo',
    
    # Retorno/Correção
    'retorno_s5501', 'retorno_s5501_tributos',
    'retorno_s5501_contrib', 'retorno_s5501_irrf',
    'calcAuto100_correc', 'calcAuto100_correc_detalhes',
    'calcAutoParc_correc', 'calcAutoParc_correc_detalhes',
]

total_ok = 0
total_err = 0

for table in MIGRATION_ORDER:
    result = migrate_table(sqlite_conn, pg_conn, table)
    if result > 0:
        total_ok += result
    elif result < 0:
        total_err += 1

# Check for unmigrated SQLite tables
sqlite_cur = sqlite_conn.cursor()
sqlite_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence'")
all_sqlite = {row[0].lower() for row in sqlite_cur.fetchall()}
migrated = {t.lower() for t in MIGRATION_ORDER}
missed = all_sqlite - migrated
if missed:
    print(f"\n--- Tabelas SQLite NÃO na lista de migração: ---")
    for t in sorted(missed):
        sqlite_cur.execute(f'SELECT COUNT(*) FROM "{t}"')
        print(f"  - {t}: {sqlite_cur.fetchone()[0]} rows")

print(f"\n=== FASE 3 CONCLUÍDA ===")
print(f"Total rows migrados: {total_ok}")
print(f"Erros: {total_err}")

sqlite_conn.close()
pg_conn.close()
