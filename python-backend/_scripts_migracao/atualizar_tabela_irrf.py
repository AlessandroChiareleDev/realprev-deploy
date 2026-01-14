import sqlite3

db_path = 's2501.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Dropar tabela antiga
    cursor.execute("DROP TABLE IF EXISTS retorno_s5501_irrf")
    
    # Criar nova tabela com FK para retorno principal
    cursor.execute("""
        CREATE TABLE retorno_s5501_irrf (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            retorno_s5501_id INTEGER NOT NULL,
            tp_cr VARCHAR NOT NULL,
            vr_cr DECIMAL(14, 2) NOT NULL,
            FOREIGN KEY (retorno_s5501_id) REFERENCES retorno_s5501(id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    print("✅ Tabela retorno_s5501_irrf atualizada com sucesso!")
    print("   IRRF agora está vinculado ao retorno principal, não aos tributos por período")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    conn.rollback()
finally:
    conn.close()
