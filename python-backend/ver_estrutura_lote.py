"""
Ver estrutura completa do último lote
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

# Mostrar linhas 10-60 (onde deve estar a estrutura crítica)
for i in range(10, min(60, len(linhas))):
    print(f"{i+1:3d}: {linhas[i].rstrip()}")
