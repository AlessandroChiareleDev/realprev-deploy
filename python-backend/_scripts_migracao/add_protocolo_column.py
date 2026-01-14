"""
Script para adicionar campo 'protocolo' na tabela repos_web_service
Data: 07/01/2026
"""

from sqlalchemy import create_engine, text
from database import SQLALCHEMY_DATABASE_URL
import sys

def add_protocolo_column():
    """Adiciona coluna protocolo à tabela repos_web_service"""
    
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # Verificar se a coluna já existe (SQLite)
            result = conn.execute(text("""
                PRAGMA table_info(repos_web_service)
            """))
            
            columns = [row[1] for row in result.fetchall()]
            
            if 'protocolo' in columns:
                print("✅ Coluna 'protocolo' já existe na tabela repos_web_service")
                return True
            
            # Adicionar coluna
            conn.execute(text("""
                ALTER TABLE repos_web_service 
                ADD COLUMN protocolo VARCHAR
            """))
            conn.commit()
            
            print("✅ Coluna 'protocolo' adicionada com sucesso à tabela repos_web_service")
            return True
            
    except Exception as e:
        print(f"❌ Erro ao adicionar coluna: {e}")
        return False

if __name__ == "__main__":
    success = add_protocolo_column()
    sys.exit(0 if success else 1)
