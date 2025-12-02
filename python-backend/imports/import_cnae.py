import csv
import os
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import Cnae

CSV_FILE = 'CNAE.txt'

def import_cnae_data():
    db = SessionLocal()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, CSV_FILE)

        if not os.path.exists(file_path):
            return {"error": f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}"}
        
        # Get initial row count
        initial_row_count = db.query(Cnae).count()
        
        # Delete existing Cnae records before importing
        db.query(Cnae).delete()
        db.commit()
        print(f"Cleared existing data from {Cnae.__tablename__}.")

        seen_keys = set() # To track duplicates within the CSV file
        processed_rows_count = 0

        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header

            for i, row in enumerate(reader):
                processed_rows_count += 1
                if not row or len(row) < 5 or not row[0].strip():
                    print(f"Aviso na linha {i+2}: Linha ignorada por ser incompleta ou vazia: {row}")
                    continue
                
                try:
                    codcnae = row[0].strip()
                    cnae_org = row[1].strip()
                    codfpas = row[2].strip()
                    rat = Decimal(row[3].strip())
                    descr_ativ = row[4].strip()

                    key = (codcnae, codfpas)
                    if key in seen_keys:
                        print(f"Aviso na linha {i+2}: Linha duplicada no CSV, ignorada: {row}")
                        continue
                    seen_keys.add(key)

                    # Check if Cnae exists, if so, update; otherwise, create new
                    existing_cnae = db.query(Cnae).filter(
                        Cnae.codcnae == codcnae,
                        Cnae.codfpas == codfpas
                    ).first()

                    if existing_cnae:
                        existing_cnae.cnae_org = cnae_org
                        existing_cnae.rat = rat
                        existing_cnae.descr_ativ = descr_ativ
                    else:
                        new_cnae = Cnae(
                            codcnae=codcnae,
                            cnae_org=cnae_org,
                            codfpas=codfpas,
                            rat=rat,
                            descr_ativ=descr_ativ
                        )
                        db.add(new_cnae)
                    
                except ValueError as e:
                    return {"error": f"Erro de conversão de dados na linha {i+2}: {e}. Dados lidos: {row}"}
            
            db.commit()


        # Get final row count
        final_row_count = db.query(Cnae).count()
        # rows_affected now includes only newly added unique rows
        rows_affected = final_row_count - initial_row_count 

        return {
            "message": (f"Importação de CNAE concluída com sucesso. "
                        f"Total de linhas processadas no CSV: {processed_rows_count}. "
                        f"Total de registros únicos importados: {final_row_count}.")
        }

    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro inesperado: {e}"}
    finally:
        db.close()

if __name__ == "__main__":
    result = import_cnae_data()
    print(result)
