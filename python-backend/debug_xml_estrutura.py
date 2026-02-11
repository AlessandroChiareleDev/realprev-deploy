#!/usr/bin/env python3
"""Ver estrutura do XML do lote"""

import glob
from lxml import etree

# Pegar último debug_lote
files = glob.glob('debug_lote_*.xml')
if not files:
    print("❌ Nenhum arquivo debug_lote encontrado")
    exit(1)

latest = max(files, key=lambda f: f.split('_')[-1])
print(f"📄 Arquivo: {latest}\n")

# Parsear XML
tree = etree.parse(latest)
root = tree.getroot()

# Namespace do lote
ns_lote = {'lote': 'http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1'}
ns_evt = {'evt': 'http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00'}

# Pegar evento
evento_element = root.find('.//lote:evento', ns_lote)
if evento_element is None:
    print("❌ Elemento <evento> não encontrado")
    exit(1)

# Pegar evtProcTrab
evt = evento_element.find('evtProcTrab')
if evt is None:
    print("❌ evtProcTrab não encontrado")
    exit(1)

print("📊 Estrutura do evtProcTrab:")
print(f"  - Tag: {evt.tag}")
print(f"  - Atributos: {evt.attrib}")
print(f"  - Namespace declarado: {evt.nsmap if hasattr(evt, 'nsmap') else 'N/A'}")
print()

# Listar filhos diretos
print("📦 Filhos diretos do evtProcTrab:")
for i, child in enumerate(evt):
    tag_clean = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    attrs = f" {child.attrib}" if child.attrib else ""
    print(f"  {i+1}. <{tag_clean}>{attrs}")

print()

# Verificar Signature
sig = evt.find('Signature') or evt.find('{http://www.w3.org/2000/09/xmldsig#}Signature')
if sig is None:
    print("❌ Signature não encontrado")
else:
    print("✅ Signature encontrado:")
    print(f"  - Tag: {sig.tag}")
    print(f"  - Atributos: {sig.attrib}")
    print(f"  - Namespace map: {sig.nsmap if hasattr(sig, 'nsmap') else 'N/A'}")
    
    # Verificar filhos do Signature
    print(f"  - Filhos:")
    for child in sig:
        tag_clean = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        prefix = child.prefix if hasattr(child, 'prefix') else 'N/A'
        print(f"    · <{tag_clean}> (prefix: {prefix})")
