from passlib.context import CryptContext
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
import enum

# Define RoleEnum locally
class RoleEnum(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    viewer = "viewer"

Base = declarative_base()

# Define User model locally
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

def reset_password():
    db = SessionLocal()
    try:
        # Find user Lobo
        user = db.query(User).filter(User.username == "Lobo").first()
        
        if user:
            print(f"Usuário encontrado: {user.username}")
            print(f"Role: {user.role}")
            print(f"Disabled: {user.disabled}")
            
            # Reset password to "123456"
            new_password = "123456"
            user.hashed_password = pwd_context.hash(new_password)
            db.commit()
            
            print(f"\n✓ Senha resetada para: {new_password}")
            print(f"  Username: {user.username}")
            print(f"  Password: {new_password}")
        else:
            print("Usuário 'Lobo' não encontrado no banco de dados!")
            
    except Exception as e:
        print(f"Erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_password()
