"""Comparar tabelas do Supabase com tabelas do models.py local (SQLite)"""
import psycopg2
import sqlite3
import os

SUPABASE_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"
SQLITE_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")

# Tabelas do Supabase
conn_pg = psycopg2.connect(SUPABASE_URL)
cur_pg = conn_pg.cursor()
cur_pg.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
supabase_tables = set(t[0] for t in cur_pg.fetchall())

# Tabelas do SQLite local
conn_sq = sqlite3.connect(SQLITE_PATH)
cur_sq = conn_sq.cursor()
cur_sq.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
sqlite_tables = set(t[0] for t in cur_sq.fetchall())

print("=" * 60)
print("COMPARAÇÃO: SQLite Local vs Supabase (PostgreSQL)")
print("=" * 60)

# Tabelas em ambos
common = sorted(supabase_tables & sqlite_tables, key=str.lower)
print(f"\n✅ EM AMBOS ({len(common)}):")
for t in common:
    cur_sq.execute(f'SELECT count(*) FROM "{t}"')
    sq_count = cur_sq.fetchone()[0]
    cur_pg.execute(f'SELECT count(*) FROM public."{t}"')
    pg_count = cur_pg.fetchone()[0]
    status = "✓" if sq_count == pg_count else f"⚠️ DIFF"
    print(f"  {t:40s} SQLite={sq_count:>5}  Supa={pg_count:>5}  {status}")

# Só no SQLite
only_sqlite = sorted(sqlite_tables - supabase_tables, key=str.lower)
print(f"\n🔶 SÓ NO SQLITE LOCAL ({len(only_sqlite)}):")
for t in only_sqlite:
    cur_sq.execute(f'SELECT count(*) FROM "{t}"')
    print(f"  {t:40s} ({cur_sq.fetchone()[0]} registros)")

# Só no Supabase
only_supa = sorted(supabase_tables - sqlite_tables, key=str.lower)
print(f"\n🔷 SÓ NO SUPABASE ({len(only_supa)}):")
for t in only_supa:
    cur_pg.execute(f'SELECT count(*) FROM public."{t}"')
    print(f"  {t:40s} ({cur_pg.fetchone()[0]} registros)")

cur_pg.close(); conn_pg.close()
cur_sq.close(); conn_sq.close()
print("\n✅ Comparação concluída!")
