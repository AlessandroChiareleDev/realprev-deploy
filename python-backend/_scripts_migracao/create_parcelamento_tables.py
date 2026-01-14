"""
Script para criar as tabelas de parcelamento IRRF no banco de dados.
Tabelas: info_crirfs_p (ParcelamentoCRIRRF) e info_irs_p (ParcelamentoIR)
"""

import sys
import os

# Adicionar o diretório pai ao path para permitir importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Configurar conexão direta com o banco
DATABASE_URL = "sqlite:///./s2501.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Definir os modelos diretamente aqui para evitar problemas de importação
class ParcelamentoCRIRRF(Base):
    """Tabela para armazenar as parcelas do InfoCRIRRF"""
    __tablename__ = "info_crirfs_p"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Dados do parcelamento
    nro_parcela = Column(Integer, nullable=False)  # Número da parcela (1, 2, 3, etc.)
    per_apur_pgto = Column(String(7), nullable=False)  # Período MM/YYYY
    tipo_parcelamento = Column(String(20), nullable=False)  # 'art916' ou 'judicial'
    
    # Dados copiados do InfoCRIRRF original
    tpCR = Column(Integer, nullable=True)
    vrCR = Column(Numeric(14, 2), nullable=True)
    vrCR13 = Column(Numeric(14, 2), nullable=True)
    
    # FK para o InfoCRIRRF original
    info_crirrf_id = Column(Integer, ForeignKey('info_crirfs.id'), nullable=False)
    
    # FK para o IdeTrab (trabalhador)
    ide_trab_id = Column(Integer, ForeignKey('ide_trabs.id'), nullable=False)


class ParcelamentoIR(Base):
    """Tabela para armazenar as parcelas dos valores de IR (InfoIR)"""
    __tablename__ = "info_irs_p"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Dados do parcelamento
    nro_parcela = Column(Integer, nullable=False)  # Número da parcela (1, 2, 3, etc.)
    per_apur_pgto = Column(String(7), nullable=False)  # Período MM/YYYY
    tipo_parcelamento = Column(String(20), nullable=False)  # 'art916' ou 'judicial'
    
    # Dados copiados do InfoIR original (todos os campos divididos)
    vrRendTrib = Column(Numeric(14, 2), nullable=True)
    vrRendTrib13 = Column(Numeric(14, 2), nullable=True)
    vrRendMoleGrave = Column(Numeric(14, 2), nullable=True)
    vrRendMoleGrave13 = Column(Numeric(14, 2), nullable=True)
    vrRendIsen65 = Column(Numeric(14, 2), nullable=True)
    vrRendIsen65Dec = Column(Numeric(14, 2), nullable=True)
    vrJurosMora = Column(Numeric(14, 2), nullable=True)
    vrJurosMora13 = Column(Numeric(14, 2), nullable=True)
    vlrRendIsenNTrib = Column(Numeric(14, 2), nullable=True)
    descRedimentolsenNTrib = Column(String(255), nullable=True)
    vrPrevOficial = Column(Numeric(14, 2), nullable=True)
    vrPrevOficial13 = Column(Numeric(14, 2), nullable=True)
    
    # FK para o InfoIR original
    info_ir_id = Column(Integer, ForeignKey('info_irs.id'), nullable=True)
    
    # FK para o InfoCRIRRF parcelado (relacionamento com grupo)
    info_crirrf_id = Column(Integer, ForeignKey('info_crirfs.id'), nullable=False)
    
    # FK para o IdeTrab (trabalhador)
    ide_trab_id = Column(Integer, ForeignKey('ide_trabs.id'), nullable=False)

def create_parcelamento_tables():
    """Cria as tabelas de parcelamento se não existirem"""
    
    # Verificar se as tabelas já existem
    from sqlalchemy import inspect
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    tables_to_create = []
    
    if "info_crirfs_p" not in existing_tables:
        tables_to_create.append("info_crirfs_p")
        print("📋 Tabela 'info_crirfs_p' será criada...")
    else:
        print("✅ Tabela 'info_crirfs_p' já existe.")
    
    if "info_irs_p" not in existing_tables:
        tables_to_create.append("info_irs_p")
        print("📋 Tabela 'info_irs_p' será criada...")
    else:
        print("✅ Tabela 'info_irs_p' já existe.")
    
    if tables_to_create:
        # Criar apenas as tabelas que não existem
        Base.metadata.create_all(bind=engine, tables=[
            ParcelamentoCRIRRF.__table__,
            ParcelamentoIR.__table__
        ])
        print(f"\n🎉 Tabelas criadas com sucesso: {', '.join(tables_to_create)}")
    else:
        print("\n✅ Todas as tabelas de parcelamento já existem.")
    
    # Mostrar estrutura das tabelas
    print("\n📊 Estrutura das tabelas:")
    
    print("\n=== info_crirfs_p (ParcelamentoCRIRRF) ===")
    print("  - id: INTEGER (PK)")
    print("  - nro_parcela: INTEGER (número da parcela)")
    print("  - per_apur_pgto: STRING (período MM/YYYY)")
    print("  - tipo_parcelamento: STRING ('art916' ou 'judicial')")
    print("  - tpCR: INTEGER (código receita)")
    print("  - vrCR: DECIMAL(14,2) (valor IR)")
    print("  - vrCR13: DECIMAL(14,2) (valor IR 13º)")
    print("  - info_crirrf_id: FK -> info_crirfs.id")
    print("  - ide_trab_id: FK -> ide_trabs.id")
    print("  - created_at: STRING")
    
    print("\n=== info_irs_p (ParcelamentoIR) ===")
    print("  - id: INTEGER (PK)")
    print("  - nro_parcela: INTEGER (número da parcela)")
    print("  - per_apur_pgto: STRING (período MM/YYYY)")
    print("  - tipo_parcelamento: STRING ('art916' ou 'judicial')")
    print("  - vrRendTrib: DECIMAL(14,2)")
    print("  - vrRendTrib13: DECIMAL(14,2)")
    print("  - vrRendMoleGrave: DECIMAL(14,2)")
    print("  - vrRendMoleGrave13: DECIMAL(14,2)")
    print("  - vrRendIsen65: DECIMAL(14,2)")
    print("  - vrRendIsen65Dec: DECIMAL(14,2)")
    print("  - vrJurosMora: DECIMAL(14,2)")
    print("  - vrJurosMora13: DECIMAL(14,2)")
    print("  - vlrRendIsenNTrib: DECIMAL(14,2)")
    print("  - descRedimentolsenNTrib: STRING")
    print("  - vrPrevOficial: DECIMAL(14,2)")
    print("  - vrPrevOficial13: DECIMAL(14,2)")
    print("  - info_ir_id: FK -> info_irs.id")
    print("  - info_crirrf_id: FK -> info_crirfs.id")
    print("  - ide_trab_id: FK -> ide_trabs.id")
    print("  - created_at: STRING")


if __name__ == "__main__":
    print("=" * 50)
    print("CRIAÇÃO DAS TABELAS DE PARCELAMENTO IRRF")
    print("=" * 50)
    create_parcelamento_tables()
    print("\n" + "=" * 50)
    print("Concluído!")
    print("=" * 50)
