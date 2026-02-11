from decimal import Decimal

# Testar diferentes períodos
for meses in [92, 98, 99]:
    fator = Decimal('1.0')
    for i in range(meses):
        fator *= Decimal('1.005682')
    
    perc = float((fator - Decimal('1.0')) * 100)
    fator_com_1pct = fator * Decimal('1.01')
    perc_final = float((fator_com_1pct - Decimal('1.0')) * 100)
    
    print(f"{meses} meses: {perc:.2f}% → + 1% = {perc_final:.2f}%")

print(f"\nRFB espera: 68.69%")
