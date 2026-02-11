from models import TaxaSelicHistorico
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

engine = create_engine('sqlite:///s2501.db')
Session = sessionmaker(bind=engine)
session = Session()

# Verificar últimas taxas
print("=== ÚLTIMAS TAXAS SELIC ===")
ultimas = session.query(TaxaSelicHistorico).order_by(
    TaxaSelicHistorico.mes_ano.desc()
).limit(5).all()

for taxa in ultimas:
    print(f"{taxa.mes_ano.strftime('%m/%Y')}: {float(taxa.taxa_mensal * 100):.4f}%")

# Verificar especificamente FEV/2026
print("\n=== VERIFICAÇÃO FEV/2026 ===")
fev2026 = session.query(TaxaSelicHistorico).filter(
    TaxaSelicHistorico.mes_ano == datetime(2026, 2, 1)
).first()

if fev2026:
    print(f"Taxa encontrada: {float(fev2026.taxa_mensal * 100):.4f}%")
    print(f"Valor em Decimal: {fev2026.taxa_mensal}")
else:
    print("❌ Taxa de FEV/2026 NÃO encontrada!")
    print("Será necessário usar a última taxa disponível (JAN/2026)")

session.close()
