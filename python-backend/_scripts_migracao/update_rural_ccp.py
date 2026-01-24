"""
Script para atualizar 'Rural CCP' para 'Rural (Folha de Pagamento)' na tabela CNAE
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from sqlalchemy import text

def main():
    session = SessionLocal()
    try:
        # Verificar quantos registros têm 'Rural CCP'
        count_before = session.execute(text("SELECT COUNT(*) FROM cnae WHERE tipo = 'Rural CCP'")).scalar()
        print(f"Registros com 'Rural CCP': {count_before}")
        
        # Atualizar
        session.execute(text("UPDATE cnae SET tipo = 'Rural (Folha de Pagamento)' WHERE tipo = 'Rural CCP'"))
        session.commit()
        
        # Verificar resultado
        count_after = session.execute(text("SELECT COUNT(*) FROM cnae WHERE tipo = 'Rural (Folha de Pagamento)'")).scalar()
        print(f"Registros atualizados para 'Rural (Folha de Pagamento)': {count_after}")
        
        print("✓ Atualização concluída!")
        
    except Exception as e:
        print(f"Erro: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == '__main__':
    main()
