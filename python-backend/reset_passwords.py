import sqlite3
from passlib.context import CryptContext

# Configurar bcrypt
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# Conectar ao banco
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Novas senhas
new_passwords = {
    'Lobo': 'lobo123',
    'Xande': 'xande123'
}

print('🔐 Resetando senhas dos usuários...')
print('-' * 80)

for username, new_password in new_passwords.items():
    # Gerar novo hash
    new_hash = pwd_context.hash(new_password)
    
    # Atualizar senha
    cursor.execute(
        'UPDATE users SET hashed_password = ? WHERE username = ?',
        (new_hash, username)
    )
    
    print(f'✅ {username}: senha resetada para "{new_password}"')

conn.commit()

# Verificar
print('\n📊 Verificando usuários atualizados:')
print('-' * 80)
cursor.execute('SELECT id, username, role, disabled FROM users')
users = cursor.fetchall()
for user in users:
    print(f'ID: {user[0]} | Username: {user[1]} | Role: {user[2]} | Disabled: {user[3]}')

# Testar as senhas
print('\n🧪 Testando novas senhas:')
print('-' * 80)
for username, password in new_passwords.items():
    cursor.execute('SELECT hashed_password FROM users WHERE username = ?', (username,))
    result = cursor.fetchone()
    if result:
        is_valid = pwd_context.verify(password, result[0])
        status = '✅' if is_valid else '❌'
        print(f'{status} {username} com senha "{password}": {is_valid}')

conn.close()
print('\n✅ Senhas resetadas com sucesso!')
print('\n🔑 Credenciais de login:')
print('   • Lobo / lobo123')
print('   • Xande / xande123')
