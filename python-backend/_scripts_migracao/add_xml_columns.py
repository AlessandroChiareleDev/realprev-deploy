"""
Script para adicionar colunas xml_path e evento_id à tabela repos_web_service
"""
import sqlite3
from pathlib import Path

# Caminho do banco de dados
db_path = Path(__file__).parent / "s2501.db"

print(f"Conectando ao banco: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Verificar se as colunas já existem
    cursor.execute("PRAGMA table_info(repos_web_service)")
    columns = [column[1] for column in cursor.fetchall()]
    
    print(f"Colunas existentes: {columns}")
    
    # Adicionar xml_path se não existir
    if 'xml_path' not in columns:
        print("Adicionando coluna xml_path...")
        cursor.execute("ALTER TABLE repos_web_service ADD COLUMN xml_path TEXT")
        print("✅ Coluna xml_path adicionada!")
    else:
        print("ℹ️  Coluna xml_path já existe")
    
    # Adicionar evento_id se não existir
    if 'evento_id' not in columns:
        print("Adicionando coluna evento_id...")
        cursor.execute("ALTER TABLE repos_web_service ADD COLUMN evento_id TEXT")
        print("✅ Coluna evento_id adicionada!")
    else:
        print("ℹ️  Coluna evento_id já existe")
    
    # Commit das alterações
    conn.commit()
    print("\n✅ Banco de dados atualizado com sucesso!")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    conn.rollback()
finally:
    conn.close()
    print("Conexão fechada.")
