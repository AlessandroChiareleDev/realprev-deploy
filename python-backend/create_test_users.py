"""
Script para criar usuários de teste para cada perfil RBAC
"""
from database import SessionLocal
from models import User, RoleEnum
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def create_test_users():
    db = SessionLocal()
    
    test_users = [
        {
            'username': 'admin_test',
            'role': RoleEnum.admin,
            'password': 'admin123',
            'force_password_change': False
        },
        {
            'username': 'operador_test',
            'role': RoleEnum.operador,
            'password': 'operador123',
            'force_password_change': False
        },
        {
            'username': 'consulta_test',
            'role': RoleEnum.consulta,
            'password': 'consulta123',
            'force_password_change': False
        },
        {
            'username': 'user_test',
            'role': RoleEnum.user,
            'password': 'user123',
            'force_password_change': False
        }
    ]
    
    for user_data in test_users:
        existing_user = db.query(User).filter(User.username == user_data['username']).first()
        
        if existing_user:
            # Atualizar usuário existente
            existing_user.hashed_password = get_password_hash(user_data['password'])
            existing_user.role = user_data['role']
            existing_user.force_password_change = user_data['force_password_change']
            print(f"✅ Usuário '{user_data['username']}' atualizado")
        else:
            # Criar novo usuário
            new_user = User(
                username=user_data['username'],
                hashed_password=get_password_hash(user_data['password']),
                role=user_data['role'],
                force_password_change=user_data['force_password_change']
            )
            db.add(new_user)
            print(f"✅ Usuário '{user_data['username']}' criado")
    
    db.commit()
    
    print("\n📋 Resumo dos usuários de teste:")
    print("=" * 60)
    for user_data in test_users:
        print(f"Username: {user_data['username']:<20} | Password: {user_data['password']:<15} | Role: {user_data['role'].value}")
    print("=" * 60)
    
    db.close()

if __name__ == "__main__":
    create_test_users()
