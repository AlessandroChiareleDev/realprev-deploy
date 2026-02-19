"""
Script para importar cache SERPRO de serpro_cache_export.json para o banco SQLite local.
Uso: python _import_serpro_cache.py

Criado por Xande para que o Marcos (máquina Lobo) tenha cache SERPRO offline
sem precisar de credenciais SERPRO.
"""
import sqlite3
import json
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")
JSON_PATH = os.path.join(os.path.dirname(__file__), "serpro_cache_export.json")


def import_cache():
    if not os.path.exists(JSON_PATH):
        print(f"ERRO: {JSON_PATH} não encontrado!")
        return

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Renovar expires_at para +1 ano (cache nunca expira na prática)
    new_expires = (datetime.utcnow() + timedelta(days=365)).strftime("%Y-%m-%d %H:%M:%S")
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    total = 0

    # CNPJ
    for row in data.get("serpro_cache_cnpj", []):
        try:
            cur.execute(
                "INSERT OR REPLACE INTO serpro_cache_cnpj (cnpj, data, cached_at, expires_at, cached_by, source) VALUES (?, ?, ?, ?, ?, ?)",
                (row["cnpj"], row["data"], now, new_expires, "import_xande", row.get("source", "SERPRO_API"))
            )
            total += 1
        except Exception as e:
            print(f"  CNPJ {row.get('cnpj')}: ERRO - {e}")

    # CPF
    for row in data.get("serpro_cache_cpf", []):
        try:
            cur.execute(
                "INSERT OR REPLACE INTO serpro_cache_cpf (cpf, data, cached_at, expires_at, cached_by) VALUES (?, ?, ?, ?, ?)",
                (row["cpf"], row["data"], now, new_expires, "import_xande")
            )
            total += 1
        except Exception as e:
            print(f"  CPF {row.get('cpf')}: ERRO - {e}")

    # Simples
    for row in data.get("serpro_cache_simples", []):
        try:
            cur.execute(
                "INSERT OR REPLACE INTO serpro_cache_simples (cnpj, data, cached_at, expires_at, cached_by) VALUES (?, ?, ?, ?, ?)",
                (row["cnpj"], row["data"], now, new_expires, "import_xande")
            )
            total += 1
        except Exception as e:
            print(f"  Simples {row.get('cnpj')}: ERRO - {e}")

    # CAEPF
    for row in data.get("serpro_cache_caepf", []):
        try:
            cur.execute(
                "INSERT OR REPLACE INTO serpro_cache_caepf (cpf, data, cached_at, expires_at, cached_by) VALUES (?, ?, ?, ?, ?)",
                (row["cpf"], row["data"], now, new_expires, "import_xande")
            )
            total += 1
        except Exception as e:
            print(f"  CAEPF {row.get('cpf')}: ERRO - {e}")

    conn.commit()
    conn.close()
    print(f"\n✅ {total} registros importados com sucesso!")
    print(f"   Cache válido até: {new_expires}")
    print(f"   Agora consultas SERPRO funcionam offline via cache.")


if __name__ == "__main__":
    import_cache()
