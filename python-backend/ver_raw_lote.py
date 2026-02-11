#!/usr/bin/env python3
"""Ver conteúdo RAW do lote (sem parsear)"""

import glob

files = glob.glob('debug/debug_lote_*.xml')
if not files:
    print("❌ Nenhum arquivo encontrado")
    exit(1)

latest = max(files, key=lambda f: f.split('_')[-1])
print(f"📄 Arquivo: {latest}\n")

with open(latest, 'r', encoding='utf-8') as f:
    content = f.read()

# Mostrar primeiras 50 linhas
lines = content.split('\n')
for i, line in enumerate(lines[:50], 1):
    print(f"{i:3d}: {line}")

print("\n" + "="*70)

# Buscar evtProcTrab especificamente
import re
match = re.search(r'<evento[^>]*>(.*?)<evtProcTrab', content, re.DOTALL)
if match:
    print("\n🔍 Contexto ao redor de evtProcTrab:")
    context = match.group(0)
    print(context[:500])
