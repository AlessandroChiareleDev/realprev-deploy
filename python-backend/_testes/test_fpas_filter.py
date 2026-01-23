"""Teste do filtro FPAS com coop, ccp, agro"""
import sqlite3

conn = sqlite3.connect('c:/Users/marco/OneDrive/Documentos/GitHub/Projeto/python-backend/s2501.db')
cursor = conn.cursor()

# Verificar todos os valores distintos de tipo_contribuicao
print("=== VALORES DISTINTOS DE tipo_contribuicao NA TABELA FPAS ===")
cursor.execute("SELECT DISTINCT tipo_contribuicao FROM fpas ORDER BY tipo_contribuicao")
rows = cursor.fetchall()
for r in rows:
    print(f'  - "{r[0]}"')

conn.close()

print()
print("=== FILTRO: coop='S', ccp='N', agro='N' ===")
cursor.execute("SELECT tipo_contribuicao, percentual FROM fpas WHERE codfpas = 787 AND coop = 'S' AND ccp = 'N' AND agro = 'N'")
rows_filtered = cursor.fetchall()
print(f"Encontrados: {len(rows_filtered)} registros")
for r in rows_filtered:
    print(f"Tipo: {r[0]}, Perc: {r[1]}")

print()
print("=== FILTRO: coop='N', ccp='N', agro='N' ===")
cursor.execute("SELECT tipo_contribuicao, percentual FROM fpas WHERE codfpas = 787 AND coop = 'N' AND ccp = 'N' AND agro = 'N'")
rows_filtered2 = cursor.fetchall()
print(f"Encontrados: {len(rows_filtered2)} registros")
for r in rows_filtered2:
    print(f"Tipo: {r[0]}, Perc: {r[1]}")

conn.close()
