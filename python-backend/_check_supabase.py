"""Script temporário para verificar banco Supabase"""
import psycopg2

SUPABASE_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"

conn = psycopg2.connect(SUPABASE_URL)
cur = conn.cursor()

# Listar tabelas no schema public
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
tables = cur.fetchall()
print(f"\n=== TABELAS NO SCHEMA PUBLIC: {len(tables)} ===")
for t in tables:
    cur.execute(f"SELECT count(*) FROM public.\"{t[0]}\"")
    count = cur.fetchone()[0]
    print(f"  {t[0]:40s} → {count} registros")

# Listar schemas
cur.execute("SELECT schema_name FROM information_schema.schemata ORDER BY schema_name")
schemas = cur.fetchall()
print(f"\n=== SCHEMAS: {len(schemas)} ===")
for s in schemas:
    print(f"  {s[0]}")

cur.close()
conn.close()
print("\n✅ Verificação concluída!")
