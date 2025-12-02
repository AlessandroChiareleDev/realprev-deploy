from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from .. import models
import os

# Ensure all tables are created before importing data
models.Base.metadata.create_all(bind=engine)

def import_tipodepen_data():
    db: Session = SessionLocal()
    try:
        import_file_path = os.path.join(os.path.dirname(__file__), 'import_tab_tipodepen.txt')
        
        if not os.path.exists(import_file_path):
            print(f"Error: import_tab_tipodepen.txt not found at {import_file_path}")
            return

        with open(import_file_path, 'r', encoding='utf-8') as f:
            # Skip header line
            next(f) 
            for line in f:
                line = line.strip()
                if not line:
                    continue

                parts = line.split(',', 1) # Split only on the first comma
                if len(parts) != 2:
                    print(f"Skipping malformed line: {line}")
                    continue

                depen_id = int(parts[0].strip())
                descricao = parts[1].strip()

                # Check if record already exists to prevent duplicates
                existing_record = db.query(models.TipoDepen).filter(models.TipoDepen.id == depen_id).first()
                if existing_record:
                    print(f"Skipping duplicate: TipoDepen ID {depen_id} already exists.")
                    continue

                db_record = models.TipoDepen(id=depen_id, descricao=descricao)
                db.add(db_record)
        
        db.commit()
        print("Data imported successfully into TipoDepen.")
    except Exception as e:
        db.rollback()
        print(f"An error occurred during import: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting data import for TipoDepen...")
    import_tipodepen_data()
    print("Import process finished.")
