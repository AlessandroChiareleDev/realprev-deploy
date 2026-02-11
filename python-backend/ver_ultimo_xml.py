"""
Ver último XML gerado em disco
"""
import os
import glob
from pathlib import Path

xml_dir = Path("_xml_s2500")
xml_files = list(xml_dir.glob("*.xml"))

if xml_files:
    # Ordenar por data de modificação
    xml_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    ultimo = xml_files[0]
    
    print(f"📄 Último XML: {ultimo.name}")
    print(f"📊 Tamanho: {ultimo.stat().st_size} bytes")
    print(f"🕐 Modificado: {ultimo.stat().st_mtime}")
    
    # Ler primeiras 50 linhas
    print(f"\n📝 Conteúdo (primeiras 50 linhas):\n")
    with open(ultimo, 'r', encoding='utf-8') as f:
        lines = f.readlines()[:50]
        for i, line in enumerate(lines, 1):
            print(f"{i:3d}: {line.rstrip()}")
    
    # Procurar IDs
    with open(ultimo, 'r', encoding='utf-8') as f:
        content = f.read()
    
    import re
    
    # ID do evento no lote
    id_evento_match = re.search(r'<evento\s+Id="([^"]+)"', content)
    if id_evento_match:
        id_evento = id_evento_match.group(1)
        print(f"\n\n🔍 ID do <evento> (lote): {id_evento}")
        print(f"   Tamanho: {len(id_evento)} caracteres")
        if len(id_evento) > 36:
            print(f"   ❌ EXCEDE 36 caracteres em {len(id_evento) - 36}!")
    
    # ID interno do evtProcTrab
    id_interno_match = re.search(r'<evtProcTrab\s+Id="([^"]+)"', content)
    if id_interno_match:
        id_interno = id_interno_match.group(1)
        print(f"\n🔍 ID do <evtProcTrab>: {id_interno}")
        print(f"   Tamanho: {len(id_interno)} caracteres")
else:
    print("❌ Nenhum XML encontrado em _xml_s2500/")
