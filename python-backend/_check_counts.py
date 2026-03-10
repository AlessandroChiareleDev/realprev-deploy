"""Quick check: row counts on Supabase after migration"""
import psycopg2

conn = psycopg2.connect("postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres")
cur = conn.cursor()
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
tables = [r[0] for r in cur.fetchall()]

total = 0
with_data = 0
print(f"Total tabelas: {len(tables)}\n")
for t in tables:
    cur.execute(f'SELECT COUNT(*) FROM "{t}"')
    count = cur.fetchone()[0]
    total += count
    if count > 0:
        with_data += 1
    mark = "*" if count > 0 else " "
    print(f"  {mark} {t}: {count}")

print(f"\nTabelas com dados: {with_data}/{len(tables)}")
print(f"Total rows: {total}")
conn.close()
