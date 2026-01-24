"""
Script para remover a constraint UNIQUE do cpfTrab
SQLite não permite ALTER TABLE DROP CONSTRAINT, então precisamos recriar a tabela
"""
from database import engine
from sqlalchemy import text

with engine.connect() as conn:
    # Verificar estrutura atual
    result = conn.execute(text("SELECT sql FROM sqlite_master WHERE type='table' AND name='ide_trabs'"))
    row = result.fetchone()
    print("Estrutura atual:")
    print(row[0] if row else "Tabela nao encontrada")
    print()
    
    # Verificar se há índice UNIQUE separado
    result = conn.execute(text("SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name='ide_trabs'"))
    indices = result.fetchall()
    print("Indices existentes:")
    for idx in indices:
        print(f"  - {idx[0]}: {idx[1]}")
    
    # Remover índice UNIQUE se existir
    for idx in indices:
        if idx[0] and 'cpfTrab' in str(idx[1] or ''):
            print(f"\nRemovendo indice: {idx[0]}")
            conn.execute(text(f"DROP INDEX IF EXISTS {idx[0]}"))
            conn.commit()
            print("Indice removido!")

print("\nConcluido!")
