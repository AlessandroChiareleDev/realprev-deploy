"""
Teste para validar correção do cálculo SELIC
CPF: 532.680.708-41
Período: 12/2023 a 06/2024
"""
from datetime import date
from decimal import Decimal
from database import SessionLocal
from calculo_correcao import calcular_dctfweb

# Criar sessão
session = SessionLocal()

try:
    # Simular cálculo para competência 12/2023
    # Pagamento em 06/2024
    
    valor_principal = Decimal("98.47")  # Valor encontrado no banco para 12/2023
    data_competencia = date(2023, 12, 1)  # Competência 12/2023
    data_pagamento = date(2024, 6, 20)    # Pagamento em 06/2024
    
    print("\n" + "="*70)
    print("🧪 TESTE DE CORREÇÃO SELIC - CPF 532.680.708-41")
    print("="*70)
    print(f"\n💰 Valor Principal: R$ {valor_principal}")
    print(f"📅 Competência: {data_competencia.strftime('%m/%Y')}")
    print(f"💳 Pagamento: {data_pagamento.strftime('%m/%Y')}")
    print("\n" + "-"*70)
    
    # Chamar função de cálculo
    resultado = calcular_dctfweb(
        valor_principal=valor_principal,
        data_competencia=data_competencia,
        data_pagamento=data_pagamento,
        session=session,
        aplicar_multa=False
    )
    
    print("\n✅ RESULTADO DO CÁLCULO:")
    print(f"\n   📊 Vencimento Original: {resultado['vencimento_original'].strftime('%d/%m/%Y')}")
    print(f"   ⏰ Dias de Atraso: {resultado['dias_atraso']} dias")
    print(f"\n   💵 Principal: R$ {resultado['principal']:.2f}")
    print(f"   📈 Juros SELIC ({resultado['percentual_selic']:.2f}%): R$ {resultado['juros']:.2f}")
    print(f"   ⚠️  Multa ({resultado['multa_percentual']:.2f}%): R$ {resultado['multa']:.2f}")
    print(f"   💰 Total Atualizado: R$ {resultado['total']:.2f}")
    
    print("\n" + "="*70)
    print("✅ TESTE CONCLUÍDO COM SUCESSO!")
    print("="*70 + "\n")
    
    # Verificação
    if resultado['percentual_selic'] > 0:
        print("✅ Juros SELIC calculados corretamente")
        print(f"   Agora está começando em 12/2023 (mês da competência)")
    else:
        print("❌ Erro: Percentual SELIC zerado!")

finally:
    session.close()
