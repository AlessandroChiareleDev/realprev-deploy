"""
Adiciona coluna senha_encrypted na tabela certificados
"""
import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

try:
    # Verificar se coluna já existe
    cursor.execute("PRAGMA table_info(certificados)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'senha_encrypted' not in columns:
        print("Adicionando coluna senha_encrypted...")
        cursor.execute("ALTER TABLE certificados ADD COLUMN senha_encrypted TEXT")
        conn.commit()
        print("✅ Coluna senha_encrypted adicionada com sucesso!")
    else:
        print("✅ Coluna senha_encrypted já existe")
        
except Exception as e:
    print(f"❌ Erro: {e}")
    conn.rollback()
finally:
    conn.close()
