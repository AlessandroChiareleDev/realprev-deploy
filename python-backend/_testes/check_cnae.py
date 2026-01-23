import sqlite3

conn = sqlite3.connect('../s2501.db')
cursor = conn.cursor()

# Verificar registros CNAE 9700500
cursor.execute("SELECT codcnae, codfpas, cod_terc, dtinicio, dtfim FROM cnae WHERE codcnae = '9700500' ORDER BY dtinicio")
rows = cursor.fetchall()
print(f"Registros 9700500: {len(rows)}")
for r in rows:
    print(f"  CNAE: {r[0]}, FPAS: {r[1]}, Terc: {r[2]}, Início: {r[3]}, Fim: {r[4]}")

conn.close()
