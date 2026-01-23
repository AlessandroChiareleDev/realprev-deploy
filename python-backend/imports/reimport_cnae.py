"""
Script para reimportar dados CNAE com todas as colunas
"""
import sqlite3
import csv
import os

# Caminho do banco
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 's2501.db')
CNAE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CNAE.txt')

print(f"Banco: {DB_PATH}")
print(f"Arquivo: {CNAE_FILE}")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Dropar tabela existente
print("Dropando tabela cnae existente...")
cursor.execute("DROP TABLE IF EXISTS cnae")

# Criar nova tabela com todas as colunas
print("Criando nova tabela cnae...")
cursor.execute("""
    CREATE TABLE cnae (
        codcnae VARCHAR(7) NOT NULL,
        cnae_org VARCHAR(9),
        codfpas VARCHAR(3) NOT NULL,
        rat DECIMAL(5, 4) NOT NULL,
        descr_ativ VARCHAR(200),
        cod_terc VARCHAR(4) NOT NULL,
        op_simples VARCHAR(10),
        mei VARCHAR(10),
        tipo VARCHAR(40),
        PRIMARY KEY (codcnae, codfpas, cod_terc)
    )
""")

# Importar dados
print(f"Importando dados de {CNAE_FILE}...")
count = 0
errors = 0

with open(CNAE_FILE, 'r', encoding='utf-8') as f:
    # Ler como texto e processar manualmente
    lines = f.readlines()
    
    for i, line in enumerate(lines):
        if i == 0:  # Pular cabeçalho
            continue
            
        # Limpar a linha - tem formato estranho com aspas extras
        line = line.strip()
        if not line:
            continue
            
        # Remover aspas duplas e separar por vírgula
        # O arquivo tem formato: "codcnae","cnae_org","codfpas","rat","descr_ativ","cod_terc","op_simples","mei","tipo"",01/01/2013",""
        parts = []
        current = ""
        in_quotes = False
        
        for char in line:
            if char == '"':
                in_quotes = not in_quotes
            elif char == ',' and not in_quotes:
                parts.append(current.strip('"'))
                current = ""
            else:
                current += char
        parts.append(current.strip('"'))
        
        if len(parts) >= 9:
            try:
                codcnae = parts[0]
                cnae_org = parts[1] if parts[1] else None
                codfpas = parts[2]
                rat = float(parts[3]) if parts[3] else 0
                descr_ativ = parts[4] if parts[4] else None
                cod_terc = parts[5]
                op_simples = parts[6] if parts[6] else None
                mei = parts[7] if parts[7] else None
                tipo = parts[8] if parts[8] else None
                
                cursor.execute("""
                    INSERT OR REPLACE INTO cnae 
                    (codcnae, cnae_org, codfpas, rat, descr_ativ, cod_terc, op_simples, mei, tipo)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (codcnae, cnae_org, codfpas, rat, descr_ativ, cod_terc, op_simples, mei, tipo))
                count += 1
            except Exception as e:
                errors += 1
                if errors <= 5:
                    print(f"Erro linha {i+1}: {e} - {parts[:5]}...")

conn.commit()

# Verificar resultado
cursor.execute("SELECT COUNT(*) FROM cnae")
total = cursor.fetchone()[0]
print(f"\n✅ Importação concluída!")
print(f"   Registros importados: {count}")
print(f"   Total na tabela: {total}")
print(f"   Erros: {errors}")

conn.close()
