#!/usr/bin/env python3
"""Script para verificar banco de dados"""
import sqlite3

conn = sqlite3.connect('/app/s2501.db')
cursor = conn.cursor()

# Listar tabelas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()
print("\n=== TABELAS SQLite (s2501.db) ===")
for t in tables:
    print(f"  - {t[0]}")

# Contar registros principais
print("\n=== CONTAGEM DE REGISTROS ===")
main_tables = ['users', 'ide_empregadors', 'ide_trabs', 'cnae', 'fpas', 'fae', 'gilrat']
for tbl in main_tables:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {tbl}")
        count = cursor.fetchone()[0]
        print(f"  {tbl}: {count} registros")
    except:
        print(f"  {tbl}: N/A")

# Usuarios
print("\n=== USUARIOS ===")
cursor.execute("SELECT id, username, role, disabled, force_password_change FROM users")
for u in cursor.fetchall():
    print(f"  ID:{u[0]} | User: {u[1]} | Role: {u[2]} | Disabled: {u[3]} | ForceChange: {u[4]}")

# Empresas
print("\n=== EMPRESAS (ide_empregadors) ===")
cursor.execute("SELECT id, nrinsc, nome, razao_social, codCNAE FROM ide_empregadors LIMIT 5")
for e in cursor.fetchall():
    print(f"  ID:{e[0]} | CNPJ:{e[1]} | Nome:{e[2]} | Razao:{e[3]} | CNAE:{e[4]}")

# Funcionarios
print("\n=== FUNCIONARIOS (ide_trabs) ===")
cursor.execute("SELECT id, cpfTrab, company_id, data_nascimento FROM ide_trabs LIMIT 5")
for f in cursor.fetchall():
    print(f"  ID:{f[0]} | CPF:{f[1]} | EmpresaID:{f[2]} | Nasc:{f[3]}")

conn.close()
