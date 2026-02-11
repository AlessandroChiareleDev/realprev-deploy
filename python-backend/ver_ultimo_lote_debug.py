"""
Ver último lote de debug enviado
"""
from pathlib import Path
import re

debug_dir = Path("debug")
if debug_dir.exists():
    arquivos = list(debug_dir.glob("debug_lote_*.xml"))
    if arquivos:
        arquivos.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        ultimo = arquivos[0]
        
        print(f"📄 Último lote: {ultimo.name}\n")
        
        with open(ultimo, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Procurar ID do envelope
        id_envelope = re.search(r'<evento\s+Id="([^"]+)"', conteudo)
        if id_envelope:
            id_val = id_envelope.group(1)
            print(f"🔍 ID do <evento> (envelope): {id_val}")
            print(f"   Tamanho: {len(id_val)} caracteres")
            if len(id_val) > 36:
                print(f"   ❌ EXCEDE 36 em {len(id_val) - 36} caracteres!")
            else:
                print(f"   ✅ Dentro do limite (36 - {len(id_val)} = {36 - len(id_val)} chars disponíveis)")
        
        # Procurar ID interno
        id_interno = re.search(r'<evtProcTrab\s+Id="([^"]+)"', conteudo)
        if id_interno:
            id_val = id_interno.group(1)
            print(f"\n🔍 ID do <evtProcTrab> (interno): {id_val}")
            print(f"   Tamanho: {len(id_val)} caracteres")
        
        # Mostrar primeiras 25 linhas
        print(f"\n📝 Primeiras 25 linhas do lote:\n")
        for i, linha in enumerate(conteudo.split('\n')[:25], 1):
            print(f"{i:3d}: {linha}")
    else:
        print("❌ Nenhum arquivo de debug encontrado")
else:
    print("❌ Diretório debug/ não existe")
