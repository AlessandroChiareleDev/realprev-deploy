from passlib.context import CryptContext
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Enum as SQLEnum
from sqlalchemy.orm import sessionmaker, declarative_base
import enum

# Define RoleEnum locally
class RoleEnum(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    viewer = "viewer"

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(SQLEnum(RoleEnum), default=RoleEnum.viewer)
    disabled = Column(Boolean, default=False)
    force_password_change = Column(Boolean, default=False)

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./s2501.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def test_auth():
    db = SessionLocal()
    try:
        # Test password
        test_password = "123456"
        
        # Find user
        user = db.query(User).filter(User.username == "Lobo").first()
        
        if user:
            print(f"✓ Usuário encontrado: {user.username}")
            print(f"  ID: {user.id}")
            print(f"  Role: {user.role}")
            print(f"  Disabled: {user.disabled}")
            print(f"  Force password change: {user.force_password_change}")
            print(f"  Hash armazenado: {user.hashed_password[:50]}...")
            
            # Test password verification
            print(f"\nTestando senha: '{test_password}'")
            is_valid = pwd_context.verify(test_password, user.hashed_password)
            print(f"  Resultado: {'✓ VÁLIDA' if is_valid else '✗ INVÁLIDA'}")
            
            # Generate new hash for comparison
            new_hash = pwd_context.hash(test_password)
            print(f"\n  Novo hash gerado: {new_hash[:50]}...")
            print(f"  Novo hash valida: {'✓ SIM' if pwd_context.verify(test_password, new_hash) else '✗ NÃO'}")
            
        else:
            print("✗ Usuário 'Lobo' não encontrado!")
            
            # List all users
            all_users = db.query(User).all()
            print(f"\nUsuários no banco ({len(all_users)}):")
            for u in all_users:
                print(f"  - {u.username} (role: {u.role})")
            
    except Exception as e:
        print(f"✗ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_auth()
