"""
Script para criar usuário admin no SQLite (FALLBACK)
Use este script se MongoDB não estiver disponível

Uso: python create_admin_sqlite.py
"""

import sys
from pathlib import Path

# Adicionar diretório ao path
sys.path.append(str(Path(__file__).parent))

from sqlalchemy.orm import Session
from passlib.context import CryptContext
import models
from database import SessionLocal, engine, Base

# Criar todas as tabelas
Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_admin_user(username: str = "Lobo", password: str = "senha123", role: str = "admin"):
    """
    Cria usuário admin no SQLite
    
    Args:
        username: Nome do usuário
        password: Senha
        role: Papel (admin, operador, user)
    """
    db: Session = SessionLocal()
    
    try:
        # Verificar se usuário já existe
        existing_user = db.query(models.User).filter(models.User.username == username).first()
        
        if existing_user:
            print("=" * 60)
            print(f"⚠️  Usuário '{username}' JÁ EXISTE no SQLite!")
            print("=" * 60)
            print(f"ID: {existing_user.id}")
            print(f"Username: {existing_user.username}")
            print(f"Role: {existing_user.role.value}")
            print(f"Disabled: {existing_user.disabled}")
            print("=" * 60)
            
            response = input(f"\n❓ Deseja atualizar a senha de '{username}'? (s/n): ")
            if response.lower() == 's':
                hashed_password = pwd_context.hash(password)
                existing_user.hashed_password = hashed_password
                existing_user.force_password_change = False
                db.commit()
                print(f"✅ Senha de '{username}' atualizada com sucesso!")
                return True
            else:
                print("❌ Operação cancelada.")
                return False
        
        # Criar novo usuário
        hashed_password = pwd_context.hash(password)
        
        # Converter string role para Enum
        role_enum = models.RoleEnum[role] if hasattr(models.RoleEnum, role) else models.RoleEnum.user
        
        new_user = models.User(
            username=username,
            hashed_password=hashed_password,
            role=role_enum,
            disabled=False,
            force_password_change=False
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print("=" * 60)
        print("✅ USUÁRIO ADMIN CRIADO COM SUCESSO NO SQLite!")
        print("=" * 60)
        print(f"👤 Username: {username}")
        print(f"🔑 Password: {password}")
        print(f"👑 Role: {role}")
        print(f"🆔 ID: {new_user.id}")
        print("=" * 60)
        print("💡 Use essas credenciais para fazer login no sistema")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao criar usuário: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

def list_users():
    """Lista todos os usuários do SQLite"""
    db: Session = SessionLocal()
    
    try:
        users = db.query(models.User).all()
        
        if not users:
            print("📭 Nenhum usuário encontrado no SQLite")
            return
        
        print("=" * 60)
        print(f"📋 USUÁRIOS NO SQLite ({len(users)} total)")
        print("=" * 60)
        for user in users:
            print(f"👤 {user.username}")
            print(f"   ID: {user.id}")
            print(f"   Role: {user.role.value}")
            print(f"   Disabled: {user.disabled}")
            print(f"   Force Password Change: {user.force_password_change}")
            print("-" * 60)
        
    except Exception as e:
        print(f"❌ Erro ao listar usuários: {e}")
    finally:
        db.close()

def main():
    """Menu interativo"""
    print("=" * 60)
    print("🔐 GERENCIAMENTO DE USUÁRIOS - SQLite (FALLBACK)")
    print("=" * 60)
    print("1. Criar usuário ADMIN (Lobo/senha123)")
    print("2. Criar usuário customizado")
    print("3. Listar todos os usuários")
    print("4. Sair")
    print("=" * 60)
    
    choice = input("Escolha uma opção (1-4): ")
    
    if choice == "1":
        create_admin_user()
    elif choice == "2":
        username = input("Username: ")
        password = input("Password: ")
        role = input("Role (admin/operador/user) [admin]: ") or "admin"
        create_admin_user(username, password, role)
    elif choice == "3":
        list_users()
    elif choice == "4":
        print("👋 Até logo!")
        return
    else:
        print("❌ Opção inválida!")

if __name__ == "__main__":
    main()
