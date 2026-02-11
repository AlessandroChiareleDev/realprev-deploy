"""
Ver XML COMPLETO do lote assinado (últimas 100 linhas)
"""
caminho = r"Repositorio_XML\S2500\S2500_89259378249_00007551020255080128_20260202_200533_ASSINADO.xml"

with open(caminho, 'r', encoding='utf-8') as f:
    conteudo = f.read()

linhas = conteudo.split('\n')
print(f"📄 Total de linhas: {len(linhas)}\n")

# Mostrar todas as linhas (arquivo é pequeno)
for i, linha in enumerate(linhas, 1):
    print(f"{i:3d}: {linha}")

# Procurar IDs
import re
ids_encontrados = re.findall(r'Id="([^"]+)"', conteudo)
print(f"\n🔍 IDs encontrados no XML:")
for idx, id_val in enumerate(ids_encontrados, 1):
    print(f"  {idx}. {id_val} ({len(id_val)} chars)")
    if len(id_val) > 36:
        print(f"     ❌ EXCEDE 36 caracteres em {len(id_val) - 36}!")
