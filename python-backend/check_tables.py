import sqlite3
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print(f"Total: {len(tables)} tabelas\n")
for t in tables:
    name = t[0]
    count = c.execute(f"SELECT COUNT(*) FROM [{name}]").fetchone()[0]
    print(f"  {name}: {count} registros")
conn.close()
