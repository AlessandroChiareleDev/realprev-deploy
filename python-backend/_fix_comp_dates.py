import sqlite3
conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# Update compIni and compFim from 2017-10 to 2018-01
c.execute("UPDATE s2500_ide_estab SET compIni='2018-01', compFim='2018-01' WHERE id=13")
print(f"Updated {c.rowcount} row(s) in s2500_ide_estab")

# Verify
for row in c.execute("SELECT id, info_contr_id, compIni, compFim FROM s2500_ide_estab WHERE id=13"):
    print(f"After: {row}")

conn.commit()
conn.close()
print("OK")
