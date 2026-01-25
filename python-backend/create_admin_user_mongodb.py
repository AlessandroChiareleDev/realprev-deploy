"""
Script para criar usuário admin inicial no MongoDB
Uso: python create_admin_user_mongodb.py
"""

import asyncio
import logging
from datetime import datetime
from passlib.context import CryptContext
from mongodb_config import get_async_db, Collections, check_mongodb_connection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_admin_user(username: str = "Lobo", password: str = "senha123", role: str = "admin"):
    """
    Cria usuário admin no MongoDB
    
    Args:
        username: Nome do usuário (padrão: "Lobo")
        password: Senha (padrão: "senha123")
        role: Papel do usuário (padrão: "admin")
    """
    try:
        # Verificar conexão
        connected = await check_mongodb_connection()
        if not connected:
            logger.error("❌ Não foi possível conectar ao MongoDB!")
            logger.info("💡 Verifique se o MongoDB está rodando: docker-compose up -d mongo")
            return False
        
        db = await get_async_db()
        users_collection = db[Collections.USERS]
        
        # Verificar se usuário já existe
        existing_user = await users_collection.find_one({"username": username})
        if existing_user:
            logger.warning(f"⚠️  Usuário '{username}' já existe no MongoDB!")
            logger.info(f"   Role: {existing_user.get('role', 'N/A')}")
            logger.info(f"   Criado em: {existing_user.get('created_at', 'N/A')}")
            
            # Perguntar se deseja atualizar
            response = input(f"\n❓ Deseja atualizar a senha de '{username}'? (s/n): ")
            if response.lower() == 's':
                hashed_password = pwd_context.hash(password)
                await users_collection.update_one(
                    {"username": username},
                    {
                        "$set": {
                            "hashed_password": hashed_password,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                logger.info(f"✅ Senha de '{username}' atualizada com sucesso!")
                return True
            else:
                logger.info("❌ Operação cancelada.")
                return False
        
        # Criar novo usuário
        hashed_password = pwd_context.hash(password)
        user_doc = {
            "username": username,
            "hashed_password": hashed_password,
            "role": role,
            "disabled": False,
            "force_password_change": False,
            "created_at": datetime.utcnow()
        }
        
        result = await users_collection.insert_one(user_doc)
        
        logger.info("=" * 60)
        logger.info("✅ USUÁRIO ADMIN CRIADO COM SUCESSO NO MONGODB!")
        logger.info("=" * 60)
        logger.info(f"👤 Username: {username}")
        logger.info(f"🔑 Password: {password}")
        logger.info(f"👑 Role: {role}")
        logger.info(f"🆔 MongoDB ID: {result.inserted_id}")
        logger.info("=" * 60)
        logger.info("💡 Use essas credenciais para fazer login no sistema")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro ao criar usuário: {e}")
        import traceback
        traceback.print_exc()
        return False

async def list_users():
    """Lista todos os usuários do MongoDB"""
    try:
        db = await get_async_db()
        users_collection = db[Collections.USERS]
        
        users = await users_collection.find({}).to_list(length=100)
        
        if not users:
            logger.info("📭 Nenhum usuário encontrado no MongoDB")
            return
        
        logger.info("=" * 60)
        logger.info(f"📋 USUÁRIOS NO MONGODB ({len(users)} total)")
        logger.info("=" * 60)
        for user in users:
            logger.info(f"👤 {user['username']}")
            logger.info(f"   Role: {user.get('role', 'N/A')}")
            logger.info(f"   Disabled: {user.get('disabled', False)}")
            logger.info(f"   Criado em: {user.get('created_at', 'N/A')}")
            logger.info("-" * 60)
        
    except Exception as e:
        logger.error(f"❌ Erro ao listar usuários: {e}")

async def main():
    """Menu interativo"""
    print("=" * 60)
    print("🔐 GERENCIAMENTO DE USUÁRIOS - MongoDB")
    print("=" * 60)
    print("1. Criar usuário ADMIN (Lobo/senha123)")
    print("2. Criar usuário customizado")
    print("3. Listar todos os usuários")
    print("4. Sair")
    print("=" * 60)
    
    choice = input("Escolha uma opção (1-4): ")
    
    if choice == "1":
        await create_admin_user()
    elif choice == "2":
        username = input("Username: ")
        password = input("Password: ")
        role = input("Role (admin/operador/user) [admin]: ") or "admin"
        await create_admin_user(username, password, role)
    elif choice == "3":
        await list_users()
    elif choice == "4":
        print("👋 Até logo!")
        return
    else:
        print("❌ Opção inválida!")

if __name__ == "__main__":
    asyncio.run(main())
