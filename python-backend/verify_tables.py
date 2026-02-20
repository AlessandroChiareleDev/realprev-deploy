"""Quick script to verify new tables were created"""
from database import engine, Base
import models

# Create all tables
Base.metadata.create_all(bind=engine)
print("Tabelas criadas com sucesso!")

import sqlite3
conn = sqlite3.connect('s2501.db')
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
print(f"Total tabelas: {len(tables)}")

new_tables = [t[0] for t in tables if t[0] in [
    's2500_drafts', 'serpro_cache_cnpj', 'serpro_cache_cpf', 
    'serpro_cache_simples', 'serpro_cache_caepf', 's2500_worker_cache',
    'cpf_consultas_extras', 'esocial_events'
]]
print(f"Novas tabelas ({len(new_tables)}): {new_tables}")
conn.close()
