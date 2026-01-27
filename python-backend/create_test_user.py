"""Script para criar usuário de teste"""
import sys
sys.path.insert(0, '.')

from database import SessionLocal
from models import User, RoleEnum
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_test_user():
    db = SessionLocal()
    
    try:
        # Verificar se usuário Lobo já existe
        existing_user = db.query(User).filter(User.username == "Lobo").first()
        
        if existing_user:
            print(f"✅ Usuário 'Lobo' já existe no banco de dados")
            print(f"   ID: {existing_user.id}")
            print(f"   Role: {existing_user.role.value}")
            print(f"   Disabled: {existing_user.disabled}")
            
            # Atualizar senha para garantir
            new_password_hash = pwd_context.hash("lobo123")
            existing_user.hashed_password = new_password_hash
            db.commit()
            print(f"   ✅ Senha atualizada para: lobo123")
        else:
            # Criar novo usuário
            new_user = User(
                username="Lobo",
                hashed_password=pwd_context.hash("lobo123"),
                role=RoleEnum.admin,
                disabled=False,
                force_password_change=False
            )
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            print(f"✅ Usuário 'Lobo' criado com sucesso!")
            print(f"   Username: Lobo")
            print(f"   Password: lobo123")
            print(f"   Role: admin")
        
        # Listar todos os usuários
        print("\n📋 Todos os usuários no banco:")
        all_users = db.query(User).all()
        for user in all_users:
            print(f"   - {user.username} ({user.role.value}) - Disabled: {user.disabled}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_user()
