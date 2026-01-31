import sqlite3
from passlib.context import CryptContext

# Conectar ao banco
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Buscar usuários
cursor.execute('SELECT id, username, hashed_password, role FROM users')
users = cursor.fetchall()

print('📊 Usuários no banco de dados:')
print('-' * 80)
for user in users:
    print(f'ID: {user[0]} | Username: {user[1]!r} | Role: {user[3]!r}')
    print(f'Hash: {user[2][:50]}...')
    print()

# Testar senha do Lobo
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

for user in users:
    user_id, username, hash_pwd, role = user
    print(f'\n🔐 Testando senhas para usuário {username}:')
    print('-' * 80)
    test_passwords = ['lobo123', 'Lobo123', 'admin', 'admin123', '123456', 'xande123', 'Xande123']
    for pwd in test_passwords:
        is_valid = pwd_context.verify(pwd, hash_pwd)
        status = '✅' if is_valid else '❌'
        print(f'{status} Senha "{pwd}": {is_valid}')

conn.close()
