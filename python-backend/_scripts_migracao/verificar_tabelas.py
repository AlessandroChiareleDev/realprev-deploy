import sqlite3

conn = sqlite3.connect('s2501.db')
c = conn.cursor()

print("Tabelas no banco:")
c.execute('SELECT name FROM sqlite_master WHERE type="table"')
for t in c.fetchall():
    print(f"  - {t[0]}")

conn.close()
