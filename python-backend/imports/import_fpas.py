import csv
import os
from datetime import datetime
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import Fpas

CSV_FILE = 'FPAS.txt'

def import_fpas_data():
    db = SessionLocal()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, CSV_FILE)

        if not os.path.exists(file_path):
            return {"error": f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}"}
        
        initial_row_count = db.query(Fpas).count()
        
        # Delete existing Fpas records before importing
        db.query(Fpas).delete()
        db.commit()
        print(f"Cleared existing data from {Fpas.__tablename__}.")

        seen_keys = set() # To track duplicates within the CSV file
        processed_rows_count = 0

        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=',', quotechar='"')                                                                   
            next(reader)  # Skip header
                                                                                                                                   
            for i, row in enumerate(reader):
                processed_rows_count += 1
                if len(row) < 12:
                    print(f"ALERTA: Linha {rows_processed} incompleta ignorada: {row}")
                    continue
                                                                                                                                   
                try:
                    codfpas = row[0].strip()
                    tipo_contribuicao = row[1].strip()
                    percentual_decimal = Decimal(row[2].strip().replace(',', '.'))
                    cod_receita = row[3].strip()
                    cod_terc = row[4].strip() or None
                    ini_per_str = row[5].strip()
                    ini_per = datetime.strptime(ini_per_str, '%d/%m/%Y').date() if ini_per_str else None
                    fim_per_str = row[6].strip()
                    fim_per = datetime.strptime(fim_per_str, '%d/%m/%Y').date() if fim_per_str else None
                    coop = row[7].strip()
                    op_port = row[8].strip()
                    se_pf = row[9].strip()
                    pj = row[10].strip()
                    agro = row[11].strip()
                    
                    key = (codfpas, tipo_contribuicao, percentual_decimal, cod_receita, cod_terc, coop, op_port, se_pf, pj, agro)
                    if key in seen_keys:
                        print(f"Aviso na linha {i+2}: Linha duplicada no CSV, ignorada: {row}")
                        continue
                    seen_keys.add(key)

                    # Check if Fpas entry exists, if so, update; otherwise, create new
                    existing_fpas = db.query(Fpas).filter(
                        Fpas.codfpas == codfpas,
                        Fpas.tipo_contribuicao == tipo_contribuicao,
                        Fpas.percentual == percentual_decimal,
                        Fpas.cod_receita == cod_receita,
                        Fpas.cod_terc == cod_terc,
                        Fpas.coop == coop,
                        Fpas.op_port == op_port,
                        Fpas.se_pf == se_pf,
                        Fpas.pj == pj,
                        Fpas.agro == agro
                    ).first()

                    if existing_fpas:
                        existing_fpas.percentual = percentual_decimal
                        existing_fpas.cod_receita = cod_receita
                        existing_fpas.ini_per = ini_per
                        existing_fpas.fim_per = fim_per
                    else:
                        new_fpas = Fpas(
                            codfpas=codfpas,
                            tipo_contribuicao=tipo_contribuicao,
                            percentual=percentual_decimal,
                            cod_receita=cod_receita,
                            cod_terc=cod_terc,
                            ini_per=ini_per,
                            fim_per=fim_per,
                            coop=coop,
                            op_port=op_port,
                            se_pf=se_pf,
                            pj=pj,
                            agro=agro
                        )
                        db.add(new_fpas)
                                                                                                                                   
                except ValueError as e:
                    print(f"ERRO de conversão de dados na linha {rows_processed} ({row}): {e}")
                    continue  # Skip row with error and continue import
            
            db.commit()

        final_row_count = db.query(Fpas).count()
        # rows_affected now includes only newly added unique rows
        rows_affected = final_row_count - initial_row_count

        return {
            "message": (f"Importação de FPAS concluída com sucesso. "
                        f"Linhas processadas no CSV: {processed_rows_count}. "
                        f"Total de registros únicos importados: {final_row_count}.")
        }
                                                                                                                                   
    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro inesperado: {e}"}
    finally:
        db.close()
