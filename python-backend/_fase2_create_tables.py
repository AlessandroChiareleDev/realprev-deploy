"""
FASE 2: Criar todas as tabelas do SQLAlchemy no Supabase PostgreSQL
"""
import sys
import os

# Adiciona o diretório do backend ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, inspect, text

# Conexão Supabase via Session Pooler (IPv4)
SUPABASE_URL = "postgresql://postgres.smvhgoxwlthlzksodqxf:6.18.13.1.8Supa@aws-0-us-west-2.pooler.supabase.com:5432/postgres"

# Importa Base e todos os models para registrar as tabelas
import database  # isso registra Base
import models    # isso registra todos os modelos no Base.metadata

engine_pg = create_engine(SUPABASE_URL, echo=False)

print("=== FASE 2: CRIAR TABELAS NO SUPABASE ===\n")

# Verificar tabelas antes
inspector = inspect(engine_pg)
tables_before = inspector.get_table_names(schema='public')
print(f"Tabelas ANTES: {len(tables_before)}")

# Criar todas as tabelas
print("\nCriando tabelas via Base.metadata.create_all()...")
try:
    database.Base.metadata.create_all(bind=engine_pg)
    print("CREATE ALL OK!\n")
except Exception as e:
    print(f"ERRO: {e}")
    sys.exit(1)

# Verificar tabelas depois
inspector = inspect(engine_pg)
tables_after = sorted(inspector.get_table_names(schema='public'))
print(f"Tabelas DEPOIS: {len(tables_after)}")
for t in tables_after:
    # Contar colunas
    cols = inspector.get_columns(t, schema='public')
    print(f"  - {t} ({len(cols)} colunas)")

# Verificar FKs
print(f"\n--- Verificando Foreign Keys ---")
fk_count = 0
for t in tables_after:
    fks = inspector.get_foreign_keys(t, schema='public')
    if fks:
        for fk in fks:
            fk_count += 1
            print(f"  {t}.{fk['constrained_columns']} → {fk['referred_table']}.{fk['referred_columns']}")
print(f"Total FKs: {fk_count}")

# Verificar indexes
print(f"\n--- Verificando Indexes ---")
idx_count = 0
for t in tables_after:
    idxs = inspector.get_indexes(t, schema='public')
    if idxs:
        for idx in idxs:
            idx_count += 1
            print(f"  {t}: {idx['name']} ({idx['column_names']}) unique={idx.get('unique', False)}")
print(f"Total Indexes: {idx_count}")

print(f"\n=== FASE 2 CONCLUÍDA: {len(tables_after)} tabelas criadas ===")
