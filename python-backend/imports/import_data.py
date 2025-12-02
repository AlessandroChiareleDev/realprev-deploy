from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from .. import models
import os

# Ensure all tables are created before importing data
models.Base.metadata.create_all(bind=engine)

def import_tabcrprev_data():
    db: Session = SessionLocal()
    try:
        # Path to the import file, assuming it's in the parent directory
        # relative to python-backend
        import_file_path = os.path.join(os.path.dirname(__file__), 'import_tabCR.txt')
        
        if not os.path.exists(import_file_path):
            print(f"Error: import_tabCR.txt not found at {import_file_path}")
            return

        with open(import_file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                parts = line.split(';', 1) # Split only on the first semicolon
                if len(parts) != 2:
                    print(f"Skipping malformed line: {line}")
                    continue

                tp_cr_cod = parts[0].strip()
                descricao_cr = parts[1].strip()

                # Check if record already exists to prevent duplicates
                existing_record = db.query(models.tabCRPrev).filter(models.tabCRPrev.tpCRcod == tp_cr_cod).first()
                if existing_record:
                    print(f"Skipping duplicate: tpCRcod {tp_cr_cod} already exists.")
                    continue

                db_record = models.tabCRPrev(tpCRcod=tp_cr_cod, descricaoCR=descricao_cr)
                db.add(db_record)
        
        db.commit()
        print("Data imported successfully into tabCRPrev.")
    except Exception as e:
        db.rollback()
        print(f"An error occurred during import: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting data import for tabCRPrev...")
    import_tabcrprev_data()
    print("Import process finished.")
