"""
Script de SEED - Popular tabelas de lookup/referência no SQLite

Este script popula as tabelas essenciais de referência que o sistema 
precisa para funcionar (CNAE, FPAS, tabCRPrev, etc.).

Uso: python seed_database.py
Opções:
  python seed_database.py --force   (sobrescreve dados existentes)
  python seed_database.py --admin   (também cria usuário admin)
"""

import sys
import os
import json
import sqlite3
from pathlib import Path

# Adicionar diretório ao path
sys.path.append(str(Path(__file__).parent))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "s2501.db")
SEED_FILE = os.path.join(BASE_DIR, "seed_data.json")

def ensure_tables_exist():
    """Criar tabelas se não existirem (via SQLAlchemy)"""
    from database import engine, Base
    import models
    Base.metadata.create_all(bind=engine)
    print("✅ Tabelas verificadas/criadas")

def load_seed_data():
    """Carregar dados do arquivo seed_data.json"""
    if not os.path.exists(SEED_FILE):
        print(f"❌ Arquivo {SEED_FILE} não encontrado!")
        print("   Execute primeiro: python export_seed_data.py")
        sys.exit(1)
    
    with open(SEED_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def seed_table(conn, table_name, records, force=False):
    """Popular uma tabela com os dados do seed"""
    cursor = conn.cursor()
    
    # Verificar se já tem dados
    count = cursor.execute(f"SELECT COUNT(*) FROM [{table_name}]").fetchone()[0]
    
    if count > 0 and not force:
        print(f"  ⏭️  {table_name}: já tem {count} registros (use --force para sobrescrever)")
        return 0
    
    if count > 0 and force:
        cursor.execute(f"DELETE FROM [{table_name}]")
        print(f"  🗑️  {table_name}: {count} registros removidos")
    
    if not records:
        print(f"  ⚠️  {table_name}: sem dados no seed")
        return 0
    
    # Pegar colunas do primeiro registro
    columns = list(records[0].keys())
    placeholders = ", ".join(["?" for _ in columns])
    col_names = ", ".join([f"[{c}]" for c in columns])
    
    inserted = 0
    for record in records:
        values = [record.get(col) for col in columns]
        try:
            cursor.execute(f"INSERT INTO [{table_name}] ({col_names}) VALUES ({placeholders})", values)
            inserted += 1
        except sqlite3.IntegrityError as e:
            # Skip duplicates
            pass
    
    conn.commit()
    print(f"  ✅ {table_name}: {inserted} registros inseridos")
    return inserted

def create_admin_user(conn):
    """Criar usuário admin padrão"""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    cursor = conn.cursor()
    count = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    
    if count > 0:
        print(f"  ⏭️  users: já tem {count} usuário(s)")
        return
    
    hashed = pwd_context.hash("senha123")
    cursor.execute(
        "INSERT INTO users (username, hashed_password, role, disabled, force_password_change) VALUES (?, ?, ?, ?, ?)",
        ("Lobo", hashed, "admin", 0, 0)
    )
    conn.commit()
    print(f"  ✅ users: Usuário 'Lobo' criado (senha: senha123)")

def main():
    force = "--force" in sys.argv
    create_admin = "--admin" in sys.argv
    
    print("=" * 60)
    print("🌱 SEED DATABASE - Popular tabelas de referência")
    print("=" * 60)
    print(f"📁 Banco: {DB_PATH}")
    print(f"📄 Seed:  {SEED_FILE}")
    print(f"🔄 Force: {'SIM' if force else 'NÃO'}")
    print()
    
    # 1. Garantir que tabelas existem
    ensure_tables_exist()
    print()
    
    # 2. Carregar dados do seed
    seed_data = load_seed_data()
    
    # 3. Popular tabelas
    print("📊 Populando tabelas de referência:")
    conn = sqlite3.connect(DB_PATH)
    total = 0
    
    for table_name, records in seed_data.items():
        inserted = seed_table(conn, table_name, records, force)
        total += inserted
    
    # 4. Criar admin se solicitado
    if create_admin:
        print()
        print("👤 Criando usuário admin:")
        create_admin_user(conn)
    
    conn.close()
    
    print()
    print("=" * 60)
    print(f"✅ SEED COMPLETO! {total} registros inseridos")
    if not create_admin:
        print("💡 Para criar também o usuário admin, use: python seed_database.py --admin")
    print("=" * 60)

if __name__ == "__main__":
    main()
