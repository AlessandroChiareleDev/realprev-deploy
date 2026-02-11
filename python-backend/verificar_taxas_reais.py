from database import SessionLocal
from models import TaxaSelicHistorico
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal

session = SessionLocal()

mes_inicial = date(2017, 11, 1)
mes_final = date(2026, 1, 1)

fator = Decimal("1.0")
mes_atual = mes_inicial
meses_info = []

while mes_atual <= mes_final:
    taxa = session.query(TaxaSelicHistorico).filter(
        TaxaSelicHistorico.mes_ano == mes_atual
    ).first()
    
    if taxa:
        fator *= (Decimal("1.0") + taxa.taxa_mensal)
        meses_info.append({
            'mes': mes_atual.strftime('%m/%Y'),
            'taxa_decimal': float(taxa.taxa_mensal),
            'taxa_pct': float(taxa.taxa_mensal * 100)
        })
    
    mes_atual += relativedelta(months=1)

perc_acum = float((fator - Decimal("1.0")) * 100)

print(f"Total de meses: {len(meses_info)}")
print(f"SELIC acumulada: {perc_acum:.2f}%")
print(f"\nPrimeiras 10 taxas:")
for i in range(min(10, len(meses_info))):
    m = meses_info[i]
    print(f"  {m['mes']}: {m['taxa_pct']:.4f}%")

print(f"\nÚltimas 10 taxas:")
for i in range(max(0, len(meses_info) - 10), len(meses_info)):
    m = meses_info[i]
    print(f"  {m['mes']}: {m['taxa_pct']:.4f}%")

session.close()
