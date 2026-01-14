"""
Script para migrar dados de nrorecibo para protocolo
Data: 07/01/2026
"""

from sqlalchemy import create_engine, text
from database import SQLALCHEMY_DATABASE_URL

def migrar_protocolos():
    """Copia valores de nrorecibo para protocolo onde protocolo está vazio"""
    
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # Atualizar registros onde protocolo é NULL mas nrorecibo tem valor
            result = conn.execute(text("""
                UPDATE repos_web_service 
                SET protocolo = nrorecibo 
                WHERE (protocolo IS NULL OR protocolo = '') 
                AND nrorecibo IS NOT NULL 
                AND nrorecibo != ''
            """))
            conn.commit()
            
            rows_updated = result.rowcount
            print(f"✅ {rows_updated} registro(s) atualizado(s) com protocolo")
            
            # Mostrar alguns exemplos
            result = conn.execute(text("""
                SELECT id, processo, nrorecibo, protocolo 
                FROM repos_web_service 
                WHERE protocolo IS NOT NULL 
                LIMIT 5
            """))
            
            print("\n📋 Exemplos de registros atualizados:")
            for row in result.fetchall():
                print(f"   ID: {row[0]} | Processo: {row[1]} | Protocolo: {row[3]}")
            
            return True
            
    except Exception as e:
        print(f"❌ Erro ao migrar protocolos: {e}")
        return False

if __name__ == "__main__":
    import sys
    success = migrar_protocolos()
    sys.exit(0 if success else 1)
