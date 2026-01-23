"""Script para migrar tabela ide_empregadors para nova estrutura"""
import sys
import os

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)
os.chdir(backend_dir)

from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    print("="*60)
    print("MIGRANDO TABELA IDE_EMPREGADORS")
    print("="*60)
    
    # Verificar colunas atuais
    result = db.execute(text("PRAGMA table_info(ide_empregadors)")).fetchall()
    colunas = [r[1] for r in result]
    print(f"Colunas atuais: {colunas}")
    
    # Adicionar coluna ccp se não existir
    if 'ccp' not in colunas:
        print("\n1. Adicionando coluna ccp...")
        db.execute(text("ALTER TABLE ide_empregadors ADD COLUMN ccp VARCHAR(1) DEFAULT 'N'"))
        db.commit()
        print("   ✅ Coluna ccp adicionada")
    else:
        print("\n1. Coluna ccp já existe")
    
    # As colunas antigas (op_port, se_pf, pj, agro) podem permanecer por compatibilidade
    # Elas serão ignoradas pelo modelo atualizado
    
    print("\n" + "="*60)
    print("MIGRAÇÃO CONCLUÍDA!")
    print("="*60)
    print("\nNota: As colunas antigas (op_port, se_pf, pj, agro) foram mantidas")
    print("para compatibilidade com dados existentes.")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    db.rollback()
finally:
    db.close()
