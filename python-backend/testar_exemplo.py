from calculo_correcao import calcular_dctfweb
from datetime import date
from decimal import Decimal
from database import SessionLocal

# Criar sessão
session = SessionLocal()

try:
    # Exemplo do documento
    resultado = calcular_dctfweb(
        Decimal('13.64'), 
        date(2017, 10, 1),  # Competência 10/2017
        date(2026, 2, 1),    # Pagamento 02/2026
        session=session
    )

    print("="*60)
    print("TESTE DO EXEMPLO DO DOCUMENTO")
    print("="*60)
    print(f"Principal:      R$ {resultado['principal']:>10.2f}")
    print(f"Juros SELIC:    R$ {resultado['juros']:>10.2f}")
    print(f"Multa:          R$ {resultado['multa']:>10.2f}")
    print(f"Total:          R$ {resultado['total']:>10.2f}")
    print()
    print(f"Percentual SELIC: {resultado['percentual_selic']:.4f}%")
    print(f"Dias de atraso:   {resultado['dias_atraso']} dias")
    print(f"Multa %:          {resultado['multa_percentual']:.2f}%")
    print()
    print("ESPERADO DO DOCUMENTO:")
    print(f"Juros:          R$       9.50")
    print(f"Total:          R$      23.14")
    print()
    print(f"DIFERENÇA:")
    print(f"Juros:          R$ {resultado['juros'] - Decimal('9.50'):>10.2f}")
    print(f"Total:          R$ {resultado['total'] - Decimal('23.14'):>10.2f}")
    print("="*60)
finally:
    session.close()
