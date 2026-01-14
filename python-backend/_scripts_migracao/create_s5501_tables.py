"""
Script para adicionar tabelas de retorno S-5501 ao banco de dados
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import create_engine, text
from database import SQLALCHEMY_DATABASE_URL

def create_s5501_tables():
    """Cria tabelas para armazenar dados do retorno S-5501"""
    
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    
    with engine.connect() as conn:
        # Tabela principal de retornos S-5501
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS retorno_s5501 (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repos_webservice_id INTEGER NOT NULL,
                nr_rec_arq_base TEXT,
                tp_insc INTEGER,
                nr_insc TEXT,
                nr_proc_trab TEXT,
                per_apur TEXT,
                total_periodos INTEGER DEFAULT 0,
                total_contribuicoes INTEGER DEFAULT 0,
                total_irrf INTEGER DEFAULT 0,
                valor_total_contrib DECIMAL(14, 2) DEFAULT 0.00,
                valor_total_irrf DECIMAL(14, 2) DEFAULT 0.00,
                valor_total_geral DECIMAL(14, 2) DEFAULT 0.00,
                xml_path TEXT,
                dt_processamento DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (repos_webservice_id) REFERENCES repos_web_service(id)
            )
        """))
        
        # Tabela de tributos por período
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS retorno_s5501_tributos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                retorno_s5501_id INTEGER NOT NULL,
                per_ref TEXT NOT NULL,
                FOREIGN KEY (retorno_s5501_id) REFERENCES retorno_s5501(id) ON DELETE CASCADE
            )
        """))
        
        # Tabela de contribuições sociais
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS retorno_s5501_contrib (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tributo_id INTEGER NOT NULL,
                tp_cr TEXT NOT NULL,
                vr_cr DECIMAL(14, 2) NOT NULL,
                FOREIGN KEY (tributo_id) REFERENCES retorno_s5501_tributos(id) ON DELETE CASCADE
            )
        """))
        
        # Tabela de IRRF
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS retorno_s5501_irrf (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tributo_id INTEGER NOT NULL,
                tp_cr TEXT NOT NULL,
                vr_cr DECIMAL(14, 2) NOT NULL,
                FOREIGN KEY (tributo_id) REFERENCES retorno_s5501_tributos(id) ON DELETE CASCADE
            )
        """))
        
        conn.commit()
        print("✅ Tabelas de retorno S-5501 criadas com sucesso!")

if __name__ == "__main__":
    create_s5501_tables()
