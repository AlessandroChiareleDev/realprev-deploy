import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Desativar force_password_change para todos os usuários
cursor.execute("UPDATE users SET force_password_change = 0")
conn.commit()
print("force_password_change desativado para todos")

# Buscar usuários
cursor.execute("SELECT id, username, role, disabled, force_password_change FROM users")
users = cursor.fetchall()
print("\nUSUÁRIOS:")
for u in users:
    print(f"ID: {u[0]}, User: {u[1]}, Role: {u[2]}, Disabled: {u[3]}, ForceChange: {u[4]}")

conn.close()
