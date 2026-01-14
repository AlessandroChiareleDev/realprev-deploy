import sqlite3

db_path = 's2501.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Adicionar novos campos na tabela IRRF
    campos = [
        ('vr_juros_mora', 'DECIMAL(14, 2)'),
        ('vr_juros_mora_13', 'DECIMAL(14, 2)'),
        ('vr_prev_oficial', 'DECIMAL(14, 2)'),
        ('vr_prev_oficial_13', 'DECIMAL(14, 2)'),
        ('vr_rend_trib', 'DECIMAL(14, 2)'),
        ('desc_rra', 'VARCHAR'),
        ('qtd_meses_rra', 'INTEGER'),
        ('vlr_desp_advogados', 'DECIMAL(14, 2)'),
        ('vlr_desp_custas', 'DECIMAL(14, 2)')
    ]
    
    for campo, tipo in campos:
        try:
            cursor.execute(f"ALTER TABLE retorno_s5501_irrf ADD COLUMN {campo} {tipo}")
            print(f"✅ Campo {campo} adicionado")
        except sqlite3.OperationalError as e:
            if 'duplicate column name' in str(e):
                print(f"ℹ️  Campo {campo} já existe")
            else:
                raise
    
    conn.commit()
    print("\n✅ Tabela retorno_s5501_irrf atualizada com todos os campos!")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    conn.rollback()
finally:
    conn.close()
