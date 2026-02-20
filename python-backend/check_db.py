import sqlite3
conn = sqlite3.connect('s2501.db')
cur = conn.cursor()
tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("Tables:", [t[0] for t in tables])
for tbl in ['companies', 'employees', 'empresa', 'funcionario']:
    try:
        rows = cur.execute(f"SELECT * FROM {tbl} LIMIT 3").fetchall()
        cols = [d[0] for d in cur.description]
        print(f"\n{tbl} cols: {cols}")
        for r in rows:
            print(f"  {r}")
    except Exception as e:
        pass
conn.close()
