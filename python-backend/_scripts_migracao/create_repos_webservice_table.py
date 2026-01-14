import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Create repos_web_service table
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repos_web_service (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cnpjEmpr VARCHAR(255),
            cpfTrab VARCHAR(255),
            processo VARCHAR(255),
            tipo VARCHAR(255),
            nrorecibo VARCHAR(255),
            dtenvio DATETIME DEFAULT CURRENT_TIMESTAMP,
            dtrecep DATETIME,
            status VARCHAR(255),
            ocorr VARCHAR(300)
        )
    """)
    
    # Create index on cpfTrab
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_repos_cpfTrab 
        ON repos_web_service(cpfTrab)
    """)
    
    conn.commit()
    print("✓ Tabela repos_web_service criada com sucesso!")
    print("✓ Índice em cpfTrab criado com sucesso!")
    
except sqlite3.Error as e:
    print(f"✗ Erro ao criar tabela: {e}")

finally:
    conn.close()
