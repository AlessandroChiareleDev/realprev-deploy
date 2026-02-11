"""
Comparar cálculo com taxas RFB vs BACEN
"""
from decimal import Decimal

# Teste com taxa RFB (arredondada)
print("=" * 80)
print("TESTE: Taxas RFB (arredondadas) vs BACEN (precisas)")
print("=" * 80)

# NOV/2017
taxa_rfb = Decimal("0.0057")  # 0.57% conforme RFB
taxa_bacen = Decimal("0.005682")  # 0.5682% conforme BACEN

print(f"\nNOV/2017:")
print(f"  RFB: {float(taxa_rfb * 100):.2f}%")
print(f"  BACEN: {float(taxa_bacen * 100):.4f}%")

# Simular 99 meses com cada taxa
fator_rfb = Decimal("1.0")
fator_bacen = Decimal("1.0")

# Supondo todas taxas iguais (só para teste)
for i in range(99):
    fator_rfb *= (Decimal("1.0") + taxa_rfb)
    fator_bacen *= (Decimal("1.0") + taxa_bacen)

perc_rfb = float((fator_rfb - Decimal("1.0")) * 100)
perc_bacen = float((fator_bacen - Decimal("1.0")) * 100)

print(f"\nSe todas 99 taxas fossem iguais:")
print(f"  RFB (0.57%): {perc_rfb:.2f}% acumulado")
print(f"  BACEN (0.5682%): {perc_bacen:.2f}% acumulado")
print(f"  RFB esperado: 68.69%")
print(f"  BACEN atual: 99.33%")

print("\n" + "=" * 80)
print("CONCLUSÃO:")
print("As taxas no banco são do BACEN (mais precisas).")
print("A RFB usa taxas ARREDONDADAS para 2 casas decimais.")
print("=" * 80)
