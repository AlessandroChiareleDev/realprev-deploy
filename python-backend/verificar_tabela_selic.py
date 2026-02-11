from models import TaxaSelicHistorico
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///s2501.db')
Session = sessionmaker(bind=engine)
session = Session()

print("=" * 80)
print("INVESTIGAÇÃO: Tabela taxaSelicHistorico")
print("=" * 80)

# Verificar estrutura
inspector = inspect(engine)
if 'taxaSelicHistorico' in inspector.get_table_names():
    print("✅ Tabela 'taxaSelicHistorico' existe\n")
    
    # Ver colunas
    columns = inspector.get_columns('taxaSelicHistorico')
    print("Colunas:")
    for col in columns:
        print(f"  - {col['name']}: {col['type']}")
    
    # Contar registros
    count = session.query(TaxaSelicHistorico).count()
    print(f"\n📊 Total de registros: {count}")
    
    if count > 0:
        # Mostrar primeiros 10
        print("\nPrimeiros 10 registros:")
        taxas = session.query(TaxaSelicHistorico).order_by(
            TaxaSelicHistorico.mes_ano
        ).limit(10).all()
        
        for t in taxas:
            print(f"  {t.mes_ano} - Taxa: {float(t.taxa_mensal * 100):.4f}%")
    else:
        print("\n⚠️  TABELA VAZIA!")
else:
    print("❌ Tabela 'taxaSelicHistorico' NÃO existe!")
    print("\nTabelas disponíveis:")
    for table in inspector.get_table_names():
        print(f"  - {table}")

session.close()
print("=" * 80)
