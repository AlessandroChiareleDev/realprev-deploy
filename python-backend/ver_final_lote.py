"""
Ver final do último lote (onde está o Signature)
"""
from pathlib import Path

debug_dir = Path("debug")
arquivos = list(debug_dir.glob("debug_lote_*.xml"))
arquivos.sort(key=lambda x: x.stat().st_mtime, reverse=True)
ultimo = arquivos[0]

print(f"📄 {ultimo.name}\n")

with open(ultimo, 'r', encoding='utf-8') as f:
    linhas = f.readlines()

print(f"Total de linhas: {len(linhas)}\n")

# Mostrar últimas 50 linhas
inicio = max(0, len(linhas) - 50)
for i in range(inicio, len(linhas)):
    print(f"{i+1:3d}: {linhas[i].rstrip()}")
