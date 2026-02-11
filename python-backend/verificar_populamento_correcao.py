"""
Script para verificar populamento das tabelas de correção
"""
from database import SessionLocal
from models import CalcAuto100Correc, CalcAuto100CorrecDetalhe, CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe

session = SessionLocal()

print("=" * 80)
print("VERIFICAÇÃO DE POPULAMENTO - TABELAS DE CORREÇÃO")
print("=" * 80)

# 1. Tabela calcAuto100_correc (Header)
count_headers = session.query(CalcAuto100Correc).count()
print(f"\n📊 calcAuto100_correc (Headers):")
print(f"   Total de registros: {count_headers}")

if count_headers > 0:
    ultimo = session.query(CalcAuto100Correc).order_by(CalcAuto100Correc.id.desc()).first()
    print(f"   Último registro:")
    print(f"      ID: {ultimo.id}")
    print(f"      CPF: {ultimo.cpf}")
    print(f"      Processo: {ultimo.proceso}")
    print(f"      Total Tributos: {ultimo.total_tributos}")
    print(f"      Total Principal: R$ {ultimo.total_principal}")
    print(f"      Total Juros: R$ {ultimo.total_juros}")
    print(f"      Total Atualizado: R$ {ultimo.total_atualizado}")
    print(f"      Calculado em: {ultimo.calculado_em}")

# 2. Tabela calcAuto100_correc_detalhes (Detalhes)
count_detalhes = session.query(CalcAuto100CorrecDetalhe).count()
print(f"\n📋 calcAuto100_correc_detalhes (Detalhes):")
print(f"   Total de registros: {count_detalhes}")

if count_detalhes > 0:
    # Mostrar primeiros 5
    print(f"\n   Primeiros 5 registros:")
    primeiros = session.query(CalcAuto100CorrecDetalhe).limit(5).all()
    for d in primeiros:
        print(f"      ID {d.id}: {d.tipo_contribuicao} - Código {d.codigo_receita}")
        print(f"         Competência: {d.perRef}")
        print(f"         Principal: R$ {d.vrCR_original}")
        print(f"         SELIC: {d.percentual_selic}%")
        print(f"         Juros: R$ {d.valor_juros}")
        print(f"         Atualizado: R$ {d.vrCR_atualizado}")
        print()

# 3. Tabela calcAutoParc_correc (Header Parcelamento)
count_parc_headers = session.query(CalcAutoParcCorrec).count()
print(f"\n📊 calcAutoParc_correc (Headers Parcelamento):")
print(f"   Total de registros: {count_parc_headers}")

if count_parc_headers > 0:
    ultimo_parc = session.query(CalcAutoParcCorrec).order_by(CalcAutoParcCorrec.id.desc()).first()
    print(f"   Último registro:")
    print(f"      ID: {ultimo_parc.id}")
    print(f"      Parcela: {ultimo_parc.parcela}")
    print(f"      Mês/Ano Pagto: {ultimo_parc.mesano_pagto}")

# 4. Tabela calcAutoParc_correc_detalhes (Detalhes Parcelamento)
count_parc_detalhes = session.query(CalcAutoParcCorrecDetalhe).count()
print(f"\n📋 calcAutoParc_correc_detalhes (Detalhes Parcelamento):")
print(f"   Total de registros: {count_parc_detalhes}")

print("\n" + "=" * 80)
print("RESUMO:")
print(f"   ✅ Headers cálculo 100%: {count_headers}")
print(f"   ✅ Detalhes cálculo 100%: {count_detalhes}")
print(f"   ✅ Headers parcelamento: {count_parc_headers}")
print(f"   ✅ Detalhes parcelamento: {count_parc_detalhes}")
print("=" * 80)

session.close()
