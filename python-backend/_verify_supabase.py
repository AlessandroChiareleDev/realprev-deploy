"""Quick verify: count tables on Supabase"""
import psycopg2

conn = psycopg2.connect("postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres")
cur = conn.cursor()
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
tables = cur.fetchall()
print(f"Total tabelas no Supabase: {len(tables)}")
for t in tables:
    print(f"  - {t[0]}")
conn.close()
