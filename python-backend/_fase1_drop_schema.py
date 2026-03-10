"""FASE 1: DROP schema legado + verificação"""
import psycopg2

SUPA_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"

conn = psycopg2.connect(SUPA_URL)
conn.autocommit = True
cur = conn.cursor()

# 1. Contar tabelas ANTES
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
tables_before = [t[0] for t in cur.fetchall()]
print(f"ANTES: {len(tables_before)} tabelas no schema public")
for t in tables_before:
    print(f"  - {t}")

# 2. DROP CASCADE
print("\n--- EXECUTANDO DROP SCHEMA public CASCADE ---")
cur.execute("DROP SCHEMA public CASCADE")
print("DROP OK")

# 3. Recriar schema
print("--- RECRIANDO SCHEMA public ---")
cur.execute("CREATE SCHEMA public")
print("CREATE OK")

# 4. Grants (roles padrão do Supabase)
cur.execute("GRANT ALL ON SCHEMA public TO postgres")
cur.execute("GRANT USAGE ON SCHEMA public TO anon")
cur.execute("GRANT USAGE ON SCHEMA public TO authenticated")
cur.execute("GRANT USAGE ON SCHEMA public TO service_role")
print("GRANTS OK")

# 5. Verificar DEPOIS
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
tables_after = [t[0] for t in cur.fetchall()]
print(f"\nDEPOIS: {len(tables_after)} tabelas no schema public")

cur.close()
conn.close()
print("\n=== FASE 1 CONCLUÍDA ===")
