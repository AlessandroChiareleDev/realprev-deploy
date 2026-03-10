import sqlite3
conn = sqlite3.connect('s2501.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cur.fetchall()
print(f'Total tabelas SQLite: {len(tables)}')
for t in tables:
    cur.execute(f'SELECT COUNT(*) FROM [{t[0]}]')
    c = cur.fetchone()[0]
    print(f'  {t[0]:45s} {c:>6} rows')
conn.close()
