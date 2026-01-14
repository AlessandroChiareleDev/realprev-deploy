"""
Script para adicionar a coluna is_permanent à tabela user_logs
"""
from sqlalchemy import create_engine, text
from database import SQLALCHEMY_DATABASE_URL

def add_is_permanent_column():
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    
    with engine.connect() as conn:
        try:
            # Verificar se a coluna já existe
            result = conn.execute(text("PRAGMA table_info(user_logs)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'is_permanent' in columns:
                print("✓ Coluna 'is_permanent' já existe na tabela 'user_logs'")
                return
            
            # Adicionar coluna is_permanent com valor padrão False
            conn.execute(text("""
                ALTER TABLE user_logs 
                ADD COLUMN is_permanent BOOLEAN DEFAULT 0
            """))
            conn.commit()
            print("✓ Coluna 'is_permanent' adicionada com sucesso à tabela 'user_logs'")
        except Exception as e:
            print(f"✗ Erro ao adicionar coluna: {e}")
            conn.rollback()

if __name__ == "__main__":
    add_is_permanent_column()
