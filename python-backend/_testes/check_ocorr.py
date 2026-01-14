import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Verificar todos os registros com status 'S'
rows = cursor.execute('''
    SELECT id, cpfTrab, status, ocorr, dtenvio
    FROM repos_web_service 
    WHERE status = 'S'
    ORDER BY id DESC
    LIMIT 15
''').fetchall()

print("\n=== Registros com Status 'S' (Enviado com Sucesso) ===")
for r in rows:
    print(f"\nID: {r[0]}")
    print(f"CPF: {r[1]}")
    print(f"Status: {r[2]}")
    print(f"Data Envio: {r[4]}")
    print(f"Ocorr: {r[3][:150] if r[3] else 'None'}")

conn.close()
