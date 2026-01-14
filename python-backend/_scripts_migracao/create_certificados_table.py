"""
Script para criar a tabela de certificados no banco de dados
"""
import sqlite3
from pathlib import Path

# Caminho do banco de dados
db_path = Path(__file__).parent / "s2501.db"

print(f"Conectando ao banco: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Verificar se a tabela já existe
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='certificados'
    """)
    
    if cursor.fetchone():
        print("ℹ️  Tabela 'certificados' já existe")
    else:
        print("Criando tabela 'certificados'...")
        cursor.execute("""
            CREATE TABLE certificados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cnpj TEXT NOT NULL,
                nome_titular TEXT NOT NULL,
                arquivo_path TEXT NOT NULL,
                senha_hash TEXT NOT NULL,
                validade DATETIME NOT NULL,
                emissor TEXT NOT NULL,
                numero_serie TEXT UNIQUE NOT NULL,
                ativo BOOLEAN DEFAULT 1,
                upload_em DATETIME DEFAULT CURRENT_TIMESTAMP,
                upload_por TEXT NOT NULL
            )
        """)
        
        # Criar índices
        cursor.execute("CREATE INDEX idx_certificados_cnpj ON certificados(cnpj)")
        cursor.execute("CREATE INDEX idx_certificados_ativo ON certificados(ativo)")
        
        print("✅ Tabela 'certificados' criada com sucesso!")
    
    # Commit das alterações
    conn.commit()
    print("\n✅ Banco de dados atualizado com sucesso!")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    conn.rollback()
finally:
    conn.close()
    print("Conexão fechada.")
