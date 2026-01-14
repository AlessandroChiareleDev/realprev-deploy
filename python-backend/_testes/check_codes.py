import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Listar tabelas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("Tabelas:", [row[0] for row in cursor.fetchall()])

# Verificar estrutura das tabelas
try:
    cursor.execute("PRAGMA table_info(calcTrib)")
    print("\nEstrutura calcTrib:")
    for row in cursor.fetchall():
        print(f"  {row[1]} - {row[2]}")
except:
    print("Tabela calcTrib não existe")

# Buscar códigos de receita
try:
    cursor.execute("SELECT DISTINCT tpCR FROM infoCR ORDER BY tpCR")
    print("\nCódigos tpCR em infoCR:", [row[0] for row in cursor.fetchall()])
except Exception as e:
    print(f"Erro ao buscar infoCR: {e}")

conn.close()
