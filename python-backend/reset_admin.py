
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

from .models import User
from .database import SessionLocal, engine # Import engine as well to create tables if needed

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

# This is only needed if User table might not exist yet when this script runs standalone.
# If main.py always runs first, then models.Base.metadata.create_all(bind=engine) will handle it.
# For robustness, we can ensure User table is created if it doesn't exist.
User.metadata.create_all(bind=engine)


def reset_admin_user():
    db = SessionLocal()
    try:
        # Remove all existing users
        num_deleted = db.query(User).delete()
        print(f"Deleted {num_deleted} user(s).")

        # Create new admin user
        admin_username = "admin"
        admin_password = "admin"
        hashed_password = get_password_hash(admin_password)
        
        admin_user = User(
            username=admin_username,
            hashed_password=hashed_password,
            role="admin",
            disabled=False
        )
        
        db.add(admin_user)
        db.commit()
        
        print(f"Admin user '{admin_username}' created with password '{admin_password}'.")
        
    except Exception as e:
        db.rollback()
        print(f"An error occurred: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    reset_admin_user()
