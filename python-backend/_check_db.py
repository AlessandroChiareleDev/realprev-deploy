import sqlite3
c = sqlite3.connect('s2501.db')
cur = c.cursor()

# Verificar parcelamento completo
print("=== PARCELAMENTO (INSS) - TODOS OS CAMPOS ===")
cur.execute("PRAGMA table_info(parcelamento)")
cols = [r[1] for r in cur.fetchall()]
print(f"Colunas: {cols[:10]}...")  # Primeiras 10 colunas

cur.execute("SELECT parcela, mesano_pagto, cpf, proceso, basecal, basecaldec FROM parcelamento ORDER BY parcela")
for r in cur.fetchall():
    print(f"  parcela={r[0]}, mesano={r[1]}, cpf={r[2]}, basecal={r[4]}, basecaldec={r[5]}")

# Verificar info_crirfs (original)
print("\n=== INFO_CRIRFS (original) ===")
cur.execute("SELECT id, ide_trab_id, tpCR, vrCR FROM info_crirfs LIMIT 5")
for r in cur.fetchall():
    print(f"  id={r[0]}, ide_trab_id={r[1]}, tpCR={r[2]}, vrCR={r[3]}")

# Verificar info_irs (infoIR original)
print("\n=== INFO_IRS (infoIR original) ===")
cur.execute("SELECT id, info_crirrf_id, vrRendTrib, vrJurosMora FROM info_irs LIMIT 5")
for r in cur.fetchall():
    print(f"  id={r[0]}, info_crirrf_id={r[1]}, vrRendTrib={r[2]}, vrJurosMora={r[3]}")

# Verificar info_rras
print("\n=== INFO_RRAS ===")
cur.execute("SELECT id, info_crirrf_id, descRRA, qtdMesesRRA FROM info_rras LIMIT 5")
for r in cur.fetchall():
    print(f"  id={r[0]}, info_crirrf_id={r[1]}, descRRA={r[2]}, qtdMeses={r[3]}")

c.close()
