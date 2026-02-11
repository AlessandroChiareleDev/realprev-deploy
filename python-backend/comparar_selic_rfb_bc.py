"""
Comparar taxas SELIC da Receita Federal vs Banco Central
"""
from models import TaxaSelicHistorico
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal, ROUND_DOWN

engine = create_engine('sqlite:///s2501.db')
Session = sessionmaker(bind=engine)
session = Session()

print("=" * 80)
print("COMPARAÇÃO: SELIC Banco Central (no sistema) vs SELIC RFB Esperada")
print("=" * 80)
print("\nPeríodo: NOV/2017 a JAN/2026 (99 meses)")
print("\n")

# Calcular SELIC acumulada do sistema (Banco Central)
mes_inicial = date(2017, 11, 1)
mes_final = date(2026, 1, 1)

# JUROS SIMPLES (soma das taxas) - como RFB faz
soma_taxas = Decimal("0.0")
mes_atual = mes_inicial
meses = []

while mes_atual <= mes_final:
    taxa = session.query(TaxaSelicHistorico).filter(
        TaxaSelicHistorico.mes_ano == mes_atual
    ).first()
    
    if taxa:
        # RFB trunca em 4 casas decimais
        taxa_truncada = taxa.taxa_mensal.quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
        soma_taxas += taxa_truncada  # SOMA (juros simples)
        meses.append({
            'mes': mes_atual.strftime('%m/%Y'),
            'taxa': float(taxa_truncada * 100)
        })
    
    mes_atual += relativedelta(months=1)

# Calcular fator com juros simples
fator_bc = Decimal("1.0") + soma_taxas

# Adicionar 1% fixo (também soma, não multiplicação!)
fator_bc_com_1pct = Decimal("1.0") + soma_taxas + Decimal("0.01")

percentual_bc = float((fator_bc - Decimal("1.0")) * 100)
percentual_bc_com_1pct = float((fator_bc_com_1pct - Decimal("1.0")) * 100)

print(f"📊 RESULTADO SISTEMA (Banco Central):")
print(f"   Meses calculados: {len(meses)}")
print(f"   SELIC acumulada (99 meses): {percentual_bc:.2f}%")
print(f"   + 1% mês pagamento: {percentual_bc_com_1pct:.2f}%")
print(f"   Fator final: {float(fator_bc_com_1pct):.6f}")
print(f"\n")

print(f"🎯 RESULTADO ESPERADO (RFB):")
print(f"   SELIC acumulada: 68,69%")
print(f"   + 1% mês pagamento: 69,69%")
print(f"   Fator final: 1.6969")
print(f"\n")

print(f"📈 DIFERENÇA:")
diferenca = percentual_bc_com_1pct - 69.69
print(f"   {diferenca:+.2f} pontos percentuais")
print(f"\n")

# Mostrar primeiras e últimas taxas
print("🔍 AMOSTRA DE TAXAS (primeiros e últimos 5 meses):")
print("\nPrimeiros 5 meses:")
for i in range(min(5, len(meses))):
    print(f"   {meses[i]['mes']}: {meses[i]['taxa']:.4f}%")

print(f"\n... [{len(meses) - 10} meses intermediários] ...")

print("\nÚltimos 5 meses:")
for i in range(max(0, len(meses) - 5), len(meses)):
    print(f"   {meses[i]['mes']}: {meses[i]['taxa']:.4f}%")

session.close()

print("\n" + "=" * 80)
print("CONCLUSÃO:")
if abs(diferenca) > 5:
    print("⚠️  DIFERENÇA SIGNIFICATIVA detectada!")
    print("    As taxas do Banco Central podem não ser as mesmas que a RFB usa.")
    print("    A RFB pode usar taxas SELIC ajustadas ou diferentes.")
else:
    print("✅ Diferença pequena - pode ser arredondamento ou fórmula diferente.")
print("=" * 80)
