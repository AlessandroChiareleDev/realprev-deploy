import sqlite3
from datetime import datetime

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Verificar últimos registros S-5501
print("=" * 100)
print("ÚLTIMOS 10 REGISTROS S-5501")
print("=" * 100)
cursor.execute('''
    SELECT id, dt_processamento, total_periodos, total_contribuicoes, valor_total_geral 
    FROM retorno_s5501 
    ORDER BY dt_processamento DESC 
    LIMIT 10
''')
rows = cursor.fetchall()
print(f"{'ID':<5} | {'Data/Hora':<20} | {'Períodos':<10} | {'Contrib':<10} | {'Valor Total':<15}")
print("-" * 100)
for r in rows:
    valor = f"R$ {r[4]:.2f}" if r[4] else "R$ 0.00"
    print(f"{r[0]:<5} | {r[1]:<20} | {r[2] or 0:<10} | {r[3] or 0:<10} | {valor:<15}")

# Verificar registros de hoje
print("\n" + "=" * 100)
print("REGISTROS DE HOJE (07/01/2026)")
print("=" * 100)
cursor.execute('''
    SELECT id, dt_processamento, total_periodos, total_contribuicoes, valor_total_geral 
    FROM retorno_s5501 
    WHERE date(dt_processamento) = '2026-01-07'
    ORDER BY dt_processamento DESC
''')
rows_hoje = cursor.fetchall()
if rows_hoje:
    print(f"{'ID':<5} | {'Data/Hora':<20} | {'Períodos':<10} | {'Contrib':<10} | {'Valor Total':<15}")
    print("-" * 100)
    for r in rows_hoje:
        valor = f"R$ {r[4]:.2f}" if r[4] else "R$ 0.00"
        print(f"{r[0]:<5} | {r[1]:<20} | {r[2] or 0:<10} | {r[3] or 0:<10} | {valor:<15}")
else:
    print("Nenhum registro encontrado hoje")

# Verificar protocolos na tabela repos_webservice
print("\n" + "=" * 100)
print("REGISTROS REPOS_WEBSERVICE COM PROTOCOLO")
print("=" * 100)
cursor.execute('''
    SELECT id, cpfTrab, processo, protocolo, dtenvio, status 
    FROM repos_webservice 
    WHERE protocolo IS NOT NULL 
    ORDER BY id DESC 
    LIMIT 10
''')
repos_rows = cursor.fetchall()
if repos_rows:
    print(f"{'ID':<5} | {'CPF':<15} | {'Processo':<25} | {'Protocolo':<40} | {'Dt Envio':<12} | {'Status':<6}")
    print("-" * 100)
    for r in repos_rows:
        print(f"{r[0]:<5} | {r[1]:<15} | {r[2]:<25} | {r[3]:<40} | {r[4]:<12} | {r[5]:<6}")
else:
    print("Nenhum registro com protocolo")

conn.close()
print("\n✅ Verificação concluída")
