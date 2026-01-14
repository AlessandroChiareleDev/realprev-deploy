"""
Script para limpar todos os dados de retorno S-5501
"""
from database import SessionLocal, engine
from models import RetornoS5501, RetornoS5501Tributo, RetornoS5501Contrib, RetornoS5501IRRF

def limpar_dados_s5501():
    """Remove todos os registros de retorno S-5501"""
    db = SessionLocal()
    try:
        # Deletar em ordem devido às foreign keys
        print("Deletando IRRF...")
        count_irrf = db.query(RetornoS5501IRRF).delete()
        print(f"  ✅ {count_irrf} registros deletados")
        
        print("Deletando Contribuições...")
        count_contrib = db.query(RetornoS5501Contrib).delete()
        print(f"  ✅ {count_contrib} registros deletados")
        
        print("Deletando Tributos...")
        count_tributos = db.query(RetornoS5501Tributo).delete()
        print(f"  ✅ {count_tributos} registros deletados")
        
        print("Deletando Retornos S-5501...")
        count_retornos = db.query(RetornoS5501).delete()
        print(f"  ✅ {count_retornos} registros deletados")
        
        db.commit()
        print("\n✅ Todos os dados S-5501 foram removidos com sucesso!")
        print("Você pode reprocessar o XML agora.")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao deletar dados: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    limpar_dados_s5501()
