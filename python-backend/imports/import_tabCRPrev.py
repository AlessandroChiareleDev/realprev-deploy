
import sqlalchemy
from sqlalchemy.orm import sessionmaker

from .models import tabCRPrev
from .database import SessionLocal, engine 

# Database connection
# DATABASE_URL = "sqlite:///s2501.db"
# engine = sqlalchemy.create_engine(DATABASE_URL)
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def import_data():
    db = SessionLocal()
    try:
        results = db.query(tabCRPrev).all()
        for row in results:
            print(f"id: {row.id}, tpCRcod: {row.tpCRcod}, descricaoCR: {row.descricaoCR}")
    finally:
        db.close()

if __name__ == "__main__":
    import_data()
