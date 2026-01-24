#!/usr/bin/env python3
"""
Script para resetar senha de usuário
Uso: python reset_password.py <username> <nova_senha>
"""
import sys
import sqlite3
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def reset_password(username: str, new_password: str):
    conn = sqlite3.connect('/app/s2501.db')
    cursor = conn.cursor()
    
    # Verificar se usuário existe
    cursor.execute("SELECT id, username FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    if not user:
        print(f"❌ Usuário '{username}' não encontrado!")
        conn.close()
        return False
    
    # Gerar hash da nova senha
    hashed = pwd_context.hash(new_password)
    
    # Atualizar senha e desativar force_password_change
    cursor.execute(
        "UPDATE users SET hashed_password = ?, force_password_change = 0 WHERE username = ?",
        (hashed, username)
    )
    conn.commit()
    conn.close()
    
    print(f"✅ Senha do usuário '{username}' resetada com sucesso!")
    print(f"   Nova senha: {new_password}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python reset_password.py <username> <nova_senha>")
        print("Exemplo: python reset_password.py Lobo 123456")
        sys.exit(1)
    
    username = sys.argv[1]
    new_password = sys.argv[2]
    reset_password(username, new_password)
