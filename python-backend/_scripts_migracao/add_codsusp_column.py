"""
Script para adicionar a coluna codSusp à tabela info_proc_rets
Execute este script uma vez para atualizar o banco de dados
"""

from database import engine
from sqlalchemy import text

def add_codsusp_column():
    """Adiciona a coluna codSusp à tabela info_proc_rets se ela não existir"""
    
    with engine.connect() as connection:
        # Verifica se a coluna já existe
        result = connection.execute(text("""
            SELECT COUNT(*) 
            FROM information_schema.columns 
            WHERE table_name='info_proc_rets' 
            AND column_name='codSusp'
        """))
        
        exists = result.scalar() > 0
        
        if not exists:
            print("Adicionando coluna codSusp à tabela info_proc_rets...")
            connection.execute(text("""
                ALTER TABLE info_proc_rets 
                ADD COLUMN codSusp VARCHAR(255)
            """))
            connection.commit()
            print("Coluna codSusp adicionada com sucesso!")
        else:
            print("Coluna codSusp já existe na tabela info_proc_rets")

if __name__ == "__main__":
    try:
        add_codsusp_column()
    except Exception as e:
        print(f"Erro ao adicionar coluna: {e}")
