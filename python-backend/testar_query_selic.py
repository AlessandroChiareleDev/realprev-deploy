"""
Script para testar query SELIC e diagnóstico
"""
from datetime import date
from database import SessionLocal
from models import TaxaSelicHistorico

session = SessionLocal()

# Teste 1: Contar registros
total = session.query(TaxaSelicHistorico).count()
print(f"✅ Total de registros na tabela: {total}")

# Teste 2: Buscar novembro/2017
mes_teste = date(2017, 11, 1)
print(f"\n🔍 Buscando taxa SELIC para: {mes_teste}")

taxa_selic = session.query(TaxaSelicHistorico).filter(
    TaxaSelicHistorico.mes_ano == mes_teste
).first()

if taxa_selic:
    print(f"✅ ENCONTROU!")
    print(f"   mes_ano: {taxa_selic.mes_ano}")
    print(f"   taxa_mensal: {taxa_selic.taxa_mensal} ({float(taxa_selic.taxa_mensal) * 100:.4f}%)")
    print(f"   fonte: {taxa_selic.fonte}")
else:
    print(f"❌ NÃO ENCONTROU para {mes_teste}")
    print(f"\n📋 Primeiros 5 registros da tabela:")
    primeiros = session.query(TaxaSelicHistorico).order_by(TaxaSelicHistorico.mes_ano).limit(5).all()
    for t in primeiros:
        print(f"   {t.mes_ano} - Taxa: {t.taxa_mensal}")
    
    print(f"\n📋 Últimos 5 registros da tabela:")
    ultimos = session.query(TaxaSelicHistorico).order_by(TaxaSelicHistorico.mes_ano.desc()).limit(5).all()
    for t in ultimos:
        print(f"   {t.mes_ano} - Taxa: {t.taxa_mensal}")

session.close()
