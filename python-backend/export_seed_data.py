"""
Exportar dados de lookup/referência do SQLite para JSON
Uso: python export_seed_data.py
"""

import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "s2501.db")
OUTPUT_PATH = os.path.join(BASE_DIR, "seed_data.json")

# Tabelas de lookup/referência que precisam ser pré-populadas
LOOKUP_TABLES = [
    "cnae",
    "fpas",
    "tabCRPrev",
    "tipo_depen",
    "gilrat",
    "fae",
    "cod_receita_inss",
    "taxa_selic_historico",
]

def export_data():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    seed_data = {}
    
    for table in LOOKUP_TABLES:
        cursor.execute(f"SELECT * FROM [{table}]")
        rows = cursor.fetchall()
        seed_data[table] = [dict(row) for row in rows]
        print(f"  {table}: {len(rows)} registros exportados")
    
    conn.close()
    
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(seed_data, f, ensure_ascii=False, indent=2, default=str)
    
    size_mb = os.path.getsize(OUTPUT_PATH) / 1024 / 1024
    print(f"\n✅ Exportado para: {OUTPUT_PATH}")
    print(f"📦 Tamanho: {size_mb:.2f} MB")
    print(f"📊 Total: {sum(len(v) for v in seed_data.values())} registros em {len(LOOKUP_TABLES)} tabelas")

if __name__ == "__main__":
    print("=" * 60)
    print("📤 EXPORTANDO DADOS DE LOOKUP/REFERÊNCIA")
    print("=" * 60)
    export_data()
