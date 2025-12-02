import csv
import os
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import CodReceitaINSS

CSV_FILE = 'cod_receita_inss.txt'

def import_cod_receita_inss_data():
    db = SessionLocal()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, CSV_FILE)

        if not os.path.exists(file_path):
            return {"error": f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}"}
        
        initial_row_count = db.query(CodReceitaINSS).count()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header

            for i, row in enumerate(reader):
                if not row or len(row) < 3 or not row[0].strip():
                    print(f"Aviso na linha {i+2}: Linha ignorada por ser incompleta ou vazia: {row}")
                    continue
                
                try:
                    id_val = row[0].strip()
                    cod_receita = row[1].strip()
                    descricao = row[2].strip()

                    # Check if CodReceitaINSS exists, if so, update; otherwise, create new
                    existing_cod_receita = db.query(CodReceitaINSS).filter(CodReceitaINSS.id == id_val).first()

                    if existing_cod_receita:
                        existing_cod_receita.cod_receita = cod_receita
                        existing_cod_receita.descricao = descricao
                    else:
                        new_cod_receita = CodReceitaINSS(
                            id=id_val,
                            cod_receita=cod_receita,
                            descricao=descricao
                        )
                        db.add(new_cod_receita)
                    
                except IntegrityError:
                    db.rollback()
                    return {"error": f"Erro de integridade no banco de dados na linha {i+2}. Verifique chaves duplicadas. Dados: {row}"}
            
            db.commit()

        final_row_count = db.query(CodReceitaINSS).count()
        rows_affected = final_row_count - initial_row_count

        return {
            "message": (f"Importação de CodReceitaINSS concluída com sucesso. "
                        f"Total de registros: {final_row_count}. "
                        f"Registros adicionados/atualizados: {rows_affected}.")
        }

    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro inesperado: {e}"}
    finally:
        db.close()

if __name__ == "__main__":
    result = import_cod_receita_inss_data()
    print(result)
