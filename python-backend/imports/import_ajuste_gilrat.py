import csv
import os
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import AjusteGilrat

CSV_FILE = 'ajuste_gilrat.txt'

def import_ajuste_gilrat_data():
    db = SessionLocal()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, CSV_FILE)

        if not os.path.exists(file_path):
            return {"error": f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}"}
        
        initial_row_count = db.query(AjusteGilrat).count()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header

            for i, row in enumerate(reader):
                if not row or len(row) < 3 or not row[0].strip():
                    print(f"Aviso na linha {i+2}: Linha ignorada por ser incompleta ou vazia: {row}")
                    continue
                
                try:
                    ano = int(row[0].strip())
                    percentual = Decimal(row[1].strip())
                    cpffuncionario = row[2].strip().replace('.', '').replace('-', '')

                    # Check if AjusteGilrat exists, if so, update; otherwise, create new
                    existing_ajuste = db.query(AjusteGilrat).filter(
                        AjusteGilrat.ano == ano,
                        AjusteGilrat.cpffuncionario == cpffuncionario
                    ).first()

                    if existing_ajuste:
                        existing_ajuste.percentual = percentual
                    else:
                        new_ajuste = AjusteGilrat(
                            ano=ano,
                            percentual=percentual,
                            cpffuncionario=cpffuncionario
                        )
                        db.add(new_ajuste)
                    
                except ValueError as e:
                    return {"error": f"Erro de conversão de dados na linha {i+2}: {e}. Dados lidos: {row}"}
                except IntegrityError:
                    db.rollback()
                    return {"error": f"Erro de integridade no banco de dados na linha {i+2}. Verifique chaves duplicadas. Dados: {row}"}
            
            db.commit()

        final_row_count = db.query(AjusteGilrat).count()
        rows_affected = final_row_count - initial_row_count

        return {
            "message": (f"Importação de AjusteGilrat concluída com sucesso. "
                        f"Total de registros: {final_row_count}. "
                        f"Registros adicionados/atualizados: {rows_affected}.")
        }

    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro inesperado: {e}"}
    finally:
        db.close()

if __name__ == "__main__":
    result = import_ajuste_gilrat_data()
    print(result)
