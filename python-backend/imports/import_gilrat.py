import csv
import os
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import Gilrat

CSV_FILE = 'cod_receita_gilrat.txt'

def import_gilrat_data():
    db = SessionLocal()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, CSV_FILE)

        if not os.path.exists(file_path):
            return {"error": f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}"}
        
        initial_row_count = db.query(Gilrat).count()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header

            for i, row in enumerate(reader):
                if not row or len(row) < 3 or not row[0].strip():
                    print(f"Aviso na linha {i+2}: Linha ignorada por ser incompleta ou vazia: {row}")
                    continue
                
                try:
                    codtp = row[0].strip()
                    tpempresa = row[1].strip()
                    codreceita = row[2].strip()

                    # Check if Gilrat exists, if so, update; otherwise, create new
                    existing_gilrat = db.query(Gilrat).filter(Gilrat.codtp == codtp).first()

                    if existing_gilrat:
                        existing_gilrat.tpempresa = tpempresa
                        existing_gilrat.codreceita = codreceita
                    else:
                        new_gilrat = Gilrat(
                            codtp=codtp,
                            tpempresa=tpempresa,
                            codreceita=codreceita
                        )
                        db.add(new_gilrat)
                    
                except IntegrityError:
                    db.rollback()
                    return {"error": f"Erro de integridade no banco de dados na linha {i+2}. Verifique chaves duplicadas. Dados: {row}"}
            
            db.commit()

        final_row_count = db.query(Gilrat).count()
        rows_affected = final_row_count - initial_row_count

        return {
            "message": (f"Importação de GILRAT concluída com sucesso. "
                        f"Total de registros: {final_row_count}. "
                        f"Registros adicionados/atualizados: {rows_affected}.")
        }

    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro inesperado: {e}"}
    finally:
        db.close()

if __name__ == "__main__":
    result = import_gilrat_data()
    print(result)
