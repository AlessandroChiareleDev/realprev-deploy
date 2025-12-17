import os
import csv
from .. import models
from ..database import SessionLocal

def import_data():
    """
    Reads data from import_tabCR.txt and populates the tabCRPrev table.
    """
    db = SessionLocal()
    try:
        # Clear existing data
        db.query(models.tabCRPrev).delete()
        print("Cleared existing data from tabCRPrev.")

        # Construct path to the data file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, "import_tabCR.txt")

        if not os.path.exists(file_path):
            return f"Error: Data file not found at {file_path}"

        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=';')
            next(reader)  # Skip header row

            for row in reader:
                if not row: continue # Skip empty rows
                
                tpCRcod, descricaoCR = row
                
                db_record = models.tabCRPrev(
                    tpCRcod=tpCRcod.strip(),
                    descricaoCR=descricaoCR.strip()
                )
                db.add(db_record)
            
        db.commit()
        return "Successfully imported data into tabCRPrev."

    except Exception as e:
        db.rollback()
        return f"An error occurred during tabCRPrev import: {e}"
    finally:
        db.close()

if __name__ == "__main__":
    result = import_data()
    print(result)