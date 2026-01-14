"""
Script para criar usuário admin de teste com force_password_change=True
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from passlib.context import CryptContext
from database import SessionLocal
from models import User, RoleEnum

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_test_admin():
    db = SessionLocal()
    try:
        # Verificar se usuário já existe
        existing_user = db.query(User).filter(User.username == "admin_test").first()
        if existing_user:
            print(f"Usuário 'admin_test' já existe (ID: {existing_user.id})")
            print(f"Force password change: {existing_user.force_password_change}")
            
            # Atualizar para forçar troca de senha
            existing_user.force_password_change = True
            existing_user.hashed_password = pwd_context.hash("senha123")
            db.commit()
            print("✅ Usuário atualizado com force_password_change=True e senha resetada para 'senha123'")
            return existing_user
        
        # Criar novo usuário admin
        hashed_password = pwd_context.hash("senha123")
        new_user = User(
            username="admin_test",
            hashed_password=hashed_password,
            role=RoleEnum.admin,
            force_password_change=True  # Forçar troca de senha no primeiro login
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print("✅ Usuário admin de teste criado com sucesso!")
        print(f"   Username: admin_test")
        print(f"   Senha: senha123")
        print(f"   Role: {new_user.role}")
        print(f"   Force Password Change: {new_user.force_password_change}")
        print(f"   ID: {new_user.id}")
        
        return new_user
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao criar usuário: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_test_admin()
