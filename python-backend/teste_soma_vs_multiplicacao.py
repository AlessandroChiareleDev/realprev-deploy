from database import SessionLocal
from models import TaxaSelicHistorico
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal

session = SessionLocal()

mes_inicial = date(2017, 11, 1)
mes_final = date(2026, 1, 1)

# MÉTODO 1: JUROS COMPOSTOS (multiplicação) - ATUAL
fator_compostos = Decimal("1.0")
mes_atual = mes_inicial

while mes_atual <= mes_final:
    taxa = session.query(TaxaSelicHistorico).filter(
        TaxaSelicHistorico.mes_ano == mes_atual
    ).first()
    
    if taxa:
        fator_compostos *= (Decimal("1.0") + taxa.taxa_mensal)  # MULTIPLICAÇÃO
    
    mes_atual += relativedelta(months=1)

perc_compostos = float((fator_compostos - Decimal("1.0")) * 100)

# MÉTODO 2: JUROS SIMPLES (soma)
soma_taxas = Decimal("0.0")
mes_atual = mes_inicial

while mes_atual <= mes_final:
    taxa = session.query(TaxaSelicHistorico).filter(
        TaxaSelicHistorico.mes_ano == mes_atual
    ).first()
    
    if taxa:
        soma_taxas += taxa.taxa_mensal  # SOMA
    
    mes_atual += relativedelta(months=1)

perc_simples = float(soma_taxas * 100)

print("=" * 80)
print("COMPARAÇÃO: JUROS SIMPLES vs JUROS COMPOSTOS")
print("=" * 80)
print(f"\n📊 JUROS COMPOSTOS (multiplicação):")
print(f"   Fator: {float(fator_compostos):.6f}")
print(f"   Percentual: {perc_compostos:.2f}%")
print(f"   + 1% fixo: {perc_compostos + 1.0:.2f}%")

print(f"\n📊 JUROS SIMPLES (soma):")
print(f"   Soma das taxas: {float(soma_taxas):.6f}")
print(f"   Percentual: {perc_simples:.2f}%")
print(f"   + 1% fixo: {perc_simples + 1.0:.2f}%")

print(f"\n🎯 RFB ESPERADO:")
print(f"   SELIC: 68.69%")
print(f"   (já inclui o 1% ou não?)")

print("\n" + "=" * 80)

session.close()
