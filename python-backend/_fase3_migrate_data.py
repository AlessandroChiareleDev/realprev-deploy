"""
FASE 3: Migrar TODOS os dados do SQLite local para Supabase PostgreSQL
Respeita ordem de FK dependencies (tabelas-pai primeiro).
"""
import sys
import os
import sqlite3
from decimal import Decimal
from datetime import datetime, date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import psycopg2
import psycopg2.extras

# Conexões
SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2501.db")
SUPABASE_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"

print("=== FASE 3: MIGRAR DADOS SQLite → Supabase PostgreSQL ===\n")

# Conectar SQLite
sqlite_conn = sqlite3.connect(SQLITE_PATH)
sqlite_conn.row_factory = sqlite3.Row

# Pegar todas as tabelas SQLite com dados
sqlite_cur = sqlite_conn.cursor()
sqlite_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence' ORDER BY name")
sqlite_tables = [row[0] for row in sqlite_cur.fetchall()]

# Mapear nomes SQLite → PostgreSQL 
# SQLite table names (case insensitive) to PG exact table names
pg_conn = psycopg2.connect(SUPABASE_URL)
pg_cur = pg_conn.cursor()
pg_cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
pg_tables = {t[0].lower(): t[0] for t in pg_cur.fetchall()}

# Verificar correspondência
print(f"SQLite: {len(sqlite_tables)} tabelas")
print(f"PostgreSQL: {len(pg_tables)} tabelas\n")

# Tabelas que existem em SQLite mas NÃO em PG (rename mapping)
# SQLite pode ter nomes antigos que mapeiam para novos nomes no PG
RENAME_MAP = {
    # sqlite_name_lower: pg_exact_name
    # Possíveis renomeações do Lobo/legacy
}

# Ordem de migração (respeitando FK dependencies)
# Nível 0: sem FK (tabelas de referência)
# Nível 1: dependem de nível 0
# etc.
# Baseado na análise do mega plano
MIGRATION_ORDER = [
    # === NÍVEL 0: Tabelas de referência (sem FK) ===
    'cnae',
    'fpas', 
    'gilrat',
    'fae',
    'cod_receita_inss',
    'tabCRPrev',
    'tipo_depen',
    'taxa_selic_historico',
    'serpro_cache_cnpj',
    'serpro_cache_cpf',
    'serpro_cache_simples',
    'serpro_cache_caepf',
    's2500_worker_cache',
    'cpf_consultas_extras',
    'users',
    'certificados',
    'procuracoes_eletronicas',
    'lanc_manu_correc',
    
    # === NÍVEL 1: Dependem de users ===
    'user_logs',
    'ide_empregadors',
    
    # === NÍVEL 2: Dependem de ide_empregadors ===
    'ide_eventos',
    'ide_procs',
    's2500_processos',
    
    # === NÍVEL 3: Dependem de ide_eventos/evt_cont_procs ===
    'evt_cont_procs',
    's2500_ide_evento',
    's2500_ide_empregador',
    's2500_info_processo',
    'repos_web_service',
    's2500_repos_web_service',
    
    # === NÍVEL 4: Dependem de evt_cont_procs ===
    'ide_trabs',
    'info_proc_rets',
    'desp_proc_juds',
    'ide_advs',
    's2500_ide_trab',
    
    # === NÍVEL 5: Dependem de ide_trabs ===
    'calc_tribs',
    'info_crirfs',
    'info_crirfs_p',
    'info_ir_complems',
    'info_valores',
    'ajuste_gilrat',
    'ResultCalc',
    'parcelamento',
    's2500_info_contr',
    
    # === NÍVEL 6: Dependem de calc_tribs/info_crirfs/info_ir_complems ===
    'info_cr_contribs',
    'info_irs',
    'info_irs_p',
    'info_rras',
    'ded_susps',
    'benef_pens',
    'info_deps',
    'pen_alims',
    'ded_depens',
    'rend_isen0561s',
    
    # === NÍVEL 7: S2500 sub-tabelas ===
    's2500_remuneracao',
    's2500_ide_estab',
    's2500_observacoes',
    's2500_mud_categ_ativ',
    's2500_unic_contr',
    's2500_abonos',
    's2500_info_interm',
    's2500_ide_periodo',
    
    # === NÍVEL 8: Correção/Retorno ===
    'retorno_s5501',
    'retorno_s5501_tributos',
    'retorno_s5501_contrib',
    'retorno_s5501_irrf',
    'calcAuto100_correc',
    'calcAuto100_correc_detalhes',
    'calcAutoParc_correc',
    'calcAutoParc_correc_detalhes',
]

def get_pg_columns(pg_cur, table_name):
    """Get column names for a PG table"""
    pg_cur.execute("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_schema='public' AND table_name=%s 
        ORDER BY ordinal_position
    """, (table_name,))
    return [row[0] for row in pg_cur.fetchall()]

def migrate_table(sqlite_conn, pg_conn, sqlite_table, pg_table):
    """Migrate data from a SQLite table to PostgreSQL"""
    sqlite_cur = sqlite_conn.cursor()
    pg_cur = pg_conn.cursor()
    
    # Count rows in SQLite
    sqlite_cur.execute(f'SELECT COUNT(*) FROM "{sqlite_table}"')
    row_count = sqlite_cur.fetchone()[0]
    
    if row_count == 0:
        print(f"  {sqlite_table} → {pg_table}: 0 rows (skip)")
        return 0
    
    # Get PG columns
    pg_columns = get_pg_columns(pg_cur, pg_table)
    
    # Get SQLite columns
    sqlite_cur.execute(f'PRAGMA table_info("{sqlite_table}")')
    sqlite_columns = [row[1] for row in sqlite_cur.fetchall()]
    
    # Find common columns (by name, case-sensitive match first, then case-insensitive)
    common_columns = []
    for pg_col in pg_columns:
        if pg_col in sqlite_columns:
            common_columns.append((pg_col, pg_col))  # (sqlite_name, pg_name)
        else:
            # Try case-insensitive match
            for sq_col in sqlite_columns:
                if sq_col.lower() == pg_col.lower():
                    common_columns.append((sq_col, pg_col))
                    break
    
    if not common_columns:
        print(f"  {sqlite_table} → {pg_table}: NO common columns! Skipping.")
        return 0
    
    sqlite_col_names = [c[0] for c in common_columns]
    pg_col_names = [c[1] for c in common_columns]
    
    # Read all data from SQLite
    cols_str = ', '.join(f'"{c}"' for c in sqlite_col_names)
    sqlite_cur.execute(f'SELECT {cols_str} FROM "{sqlite_table}"')
    rows = sqlite_cur.fetchall()
    
    # Build INSERT for PG
    pg_cols_str = ', '.join(f'"{c}"' for c in pg_col_names)
    placeholders = ', '.join(['%s'] * len(pg_col_names))
    insert_sql = f'INSERT INTO "{pg_table}" ({pg_cols_str}) VALUES ({placeholders}) ON CONFLICT DO NOTHING'
    
    # Convert rows (handle SQLite types → PG types)
    converted_rows = []
    for row in rows:
        converted = []
        for val in row:
            if isinstance(val, bytes):
                # Binary data → try decode as utf-8
                try:
                    converted.append(val.decode('utf-8'))
                except:
                    converted.append(val)
            else:
                converted.append(val)
        converted_rows.append(tuple(converted))
    
    # Batch insert
    try:
        psycopg2.extras.execute_batch(pg_cur, insert_sql, converted_rows, page_size=100)
        pg_conn.commit()
        
        # Verify count in PG
        pg_cur.execute(f'SELECT COUNT(*) FROM "{pg_table}"')
        pg_count = pg_cur.fetchone()[0]
        
        status = "✓" if pg_count == row_count else f"⚠ ({pg_count}/{row_count})"
        print(f"  {sqlite_table} → {pg_table}: {row_count} rows {status}")
        return pg_count
    except Exception as e:
        pg_conn.rollback()
        print(f"  {sqlite_table} → {pg_table}: ERRO - {e}")
        return -1

# Reset sequences for tables with SERIAL PKs after migration
def reset_sequences(pg_conn, pg_table):
    """Reset SERIAL sequence to max(id)+1 after data migration"""
    pg_cur = pg_conn.cursor()
    try:
        # Check if table has a serial id column
        pg_cur.execute(f"""
            SELECT column_name, column_default FROM information_schema.columns
            WHERE table_schema='public' AND table_name=%s 
            AND column_default LIKE 'nextval%%'
        """, (pg_table,))
        serial_cols = pg_cur.fetchall()
        
        for col_name, col_default in serial_cols:
            # Extract sequence name from nextval('sequence_name'::regclass)
            seq_name = col_default.split("'")[1]
            pg_cur.execute(f'SELECT COALESCE(MAX("{col_name}"), 0) FROM "{pg_table}"')
            max_val = pg_cur.fetchone()[0]
            if max_val > 0:
                pg_cur.execute(f"SELECT setval('{seq_name}', {max_val})")
                print(f"  ↳ Sequence {seq_name} → {max_val}")
        pg_conn.commit()
    except Exception as e:
        pg_conn.rollback()
        print(f"  ↳ Sequence reset error for {pg_table}: {e}")

# Build mapping from SQLite table names (lowercased) to actual SQLite table names
sqlite_table_map = {t.lower(): t for t in sqlite_tables}

print("--- Iniciando migração ---\n")
total_migrated = 0
total_errors = 0
total_skipped = 0

for pg_table in MIGRATION_ORDER:
    pg_exact = pg_tables.get(pg_table.lower(), pg_table)
    
    # Find matching SQLite table
    sqlite_table = sqlite_table_map.get(pg_table.lower())
    
    if not sqlite_table:
        # Check RENAME_MAP
        for old_name, new_name in RENAME_MAP.items():
            if new_name.lower() == pg_table.lower():
                sqlite_table = sqlite_table_map.get(old_name)
                break
    
    if not sqlite_table:
        print(f"  {pg_table}: não encontrada no SQLite (nova tabela)")
        total_skipped += 1
        continue
    
    result = migrate_table(sqlite_conn, pg_conn, sqlite_table, pg_exact)
    if result > 0:
        total_migrated += result
        reset_sequences(pg_conn, pg_exact)
    elif result < 0:
        total_errors += 1

# Check for SQLite tables NOT in the migration order
migrated_set = {t.lower() for t in MIGRATION_ORDER}
missed = [t for t in sqlite_tables if t.lower() not in migrated_set]
if missed:
    print(f"\n--- Tabelas SQLite NÃO migradas (não estão na ordem): ---")
    for t in missed:
        sqlite_cur = sqlite_conn.cursor()
        sqlite_cur.execute(f'SELECT COUNT(*) FROM "{t}"')
        count = sqlite_cur.fetchone()[0]
        print(f"  - {t}: {count} rows")

# Final summary
print(f"\n=== FASE 3 CONCLUÍDA ===")
print(f"Total rows migrados: {total_migrated}")
print(f"Erros: {total_errors}")
print(f"Tabelas novas (skip): {total_skipped}")

# Close connections
sqlite_conn.close()
pg_conn.close()
