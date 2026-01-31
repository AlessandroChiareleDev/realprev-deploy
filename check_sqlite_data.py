import sqlite3
import os

db_path = 'python-backend/esocial.db'
if not os.path.exists(db_path):
    print(f'❌ Banco SQLite não encontrado: {db_path}')
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print('=== TABELAS NO SQLite ===\n')
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f'{table_name}: {count} registros')

conn.close()
