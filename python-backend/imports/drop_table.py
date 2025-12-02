import sys
import os
from sqlalchemy import create_engine, inspect, text

# Add the project root to the Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from database import SQLALCHEMY_DATABASE_URL

def drop_table(table_name: str):
    try:
        engine = create_engine(SQLALCHEMY_DATABASE_URL)
        with engine.connect() as connection:
            connection.execute(text(f'DROP TABLE IF EXISTS {table_name}'))
            print(f"Tabela '{table_name}' apagada com sucesso.")
    except Exception as e:
        print(f"Erro ao apagar a tabela '{table_name}': {e}")

if __name__ == "__main__":
    drop_table("tipo_depen")
