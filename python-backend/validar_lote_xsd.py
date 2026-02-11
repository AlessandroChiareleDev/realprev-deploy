#!/usr/bin/env python3
"""Validar estrutura do lote S-2500 contra XSD"""

import glob
import os
from lxml import etree

# Procurar em vários locais possíveis
search_paths = [
    'debug/debug_lote_*.xml',
    'debug_lote_*.xml',
    'Repositorio_XML/S2500/debug_lote_*.xml',
]

files = []
for pattern in search_paths:
    files = glob.glob(pattern)
    if files:
        break

if not files:
    print("❌ Nenhum arquivo debug_lote encontrado")
    print("📁 Procurado em:", search_paths)
    exit(1)

latest = max(files, key=lambda f: f.split('_')[-1])
print(f"📄 Analisando: {latest}\n")

# Parsear XML
with open(latest, 'rb') as f:
    content = f.read()
    tree = etree.fromstring(content)

# Namespace do lote
NS = {
    'lote': 'http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1',
    'ds': 'http://www.w3.org/2000/09/xmldsig#'
}

print("=" * 70)
print("ESTRUTURA DO LOTE")
print("=" * 70)

# Tag raiz
print(f"\n1. TAG RAIZ: {tree.tag}")
print(f"   Namespaces: {tree.nsmap}")

# envioLoteEventos
envio = tree.find('.//lote:envioLoteEventos', NS)
if envio is not None:
    print(f"\n2. ENV envioLoteEventos OK")
    
    # ideEmpregador
    ide_emp = envio.find('lote:ideEmpregador', NS)
    if ide_emp is not None:
        tp_insc = ide_emp.findtext('lote:tpInsc', namespaces=NS)
        nr_insc = ide_emp.findtext('lote:nrInsc', namespaces=NS)
        print(f"   - ideEmpregador: tpInsc={tp_insc}, nrInsc={nr_insc}")
    
    # eventos/evento
    evento = envio.find('.//lote:evento', NS)
    if evento is not None:
        print(f"\n3. EVENTO:")
        evento_id = evento.get('Id')
        print(f"   - Id={evento_id}")
        
        # evtProcTrab (SEM namespace!)
        evt = evento.find('evtProcTrab')  # Nota: sem namespace!
        evt_id = None
        
        if evt is None:
            print("   ❌ evtProcTrab NÃO ENCONTRADO (sem namespace)")
            # Tentar com namespace
            evt = evento.find('evt:evtProcTrab', {'evt': 'http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00'})
            if evt is not None:
                print("   🔴 evtProcTrab ENCONTRADO COM NAMESPACE (ERRO 402!)")
                evt_id = evt.get('Id')
                print(f"   🔴 Este é o problema! Remover namespace do evtProcTrab")
            else:
                # Tentar qualquer tag que contenha evtProcTrab
                for child in evento:
                    if 'evtProcTrab' in str(child.tag):
                        evt = child
                        evt_id = evt.get('Id')
                        print(f"   🔴 Encontrado com tag: {child.tag}")
                        break
        else:
            print("   ✅ evtProcTrab encontrado (sem namespace - correto)")
            evt_id = evt.get('Id')
            print(f"   - evtProcTrab Id={evt_id}")
            
            # Verificar namespace declarado
            if evt and evt.nsmap:
                print(f"   🔴 Namespaces declarados no evtProcTrab: {evt.nsmap}")
                print(f"   🔴 CAUSA DO ERRO 402!")
            
            # Contar filhos diretos
            if evt is not None:
                filhos = list(evt)
                print(f"   - Total de filhos: {len(filhos)}")
            else:
                filhos = []
                print(f"   ❌ Não foi possível analisar filhos - evt is None")
            
            # Listar primeiros e últimos filhos
            if len(filhos) > 0:
                primeiro = filhos[0]
                ultimo = filhos[-1]
                tag_primeiro = primeiro.tag.split('}')[-1] if '}' in primeiro.tag else primeiro.tag
                tag_ultimo = ultimo.tag.split('}')[-1] if '}' in ultimo.tag else ultimo.tag
                
                print(f"   - Primeiro filho: <{tag_primeiro}>")
                print(f"   - Último filho: <{tag_ultimo}>")
                
                # Verificar se último é Signature
                if 'Signature' in tag_ultimo:
                    sig = ultimo
                    print(f"\n4. SIGNATURE (dentro de evtProcTrab):")
                    print(f"   - Tag: {sig.tag}")
                    print(f"   - xmlns:ds declarado: {'xmlns:ds' in etree.tostring(sig, encoding='unicode')[:200]}")
                    
                    # Verificar filhos da Signature
                    sig_filhos = list(sig)
                    if sig_filhos:
                        primeiro_sig = sig_filhos[0]
                        tag_sig = primeiro_sig.tag.split('}')[-1] if '}' in primeiro_sig.tag else primeiro_sig.tag
                        prefix_sig = primeiro_sig.prefix if hasattr(primeiro_sig, 'prefix') else None
                        print(f"   - Primeiro filho: <{tag_sig}> (prefix={prefix_sig})")
                else:
                    print(f"\n   ⚠️  Último filho não é Signature, é <{tag_ultimo}>")
                    
                    # Procurar Signature
                    for idx, child in enumerate(filhos):
                        tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        if 'Signature' in tag:
                            print(f"   ⚠️  Signature encontrada na posição {idx+1}/{len(filhos)}")

print("\n" + "=" * 70)
print("VERIFICAÇÕES DE CONFORMIDADE")
print("=" * 70)

# Checklist
checklist = []

# 1. evtProcTrab sem namespace
if evt is not None:
    has_xmlns = 'xmlns=' in etree.tostring(evt, encoding='unicode')[:100]
    checklist.append(("evtProcTrab sem xmlns=", not has_xmlns))

# 2. Signature com xmlns:ds
if 'sig' in locals():
    sig_str = etree.tostring(sig, encoding='unicode')[:300]
    has_xmlns_ds = 'xmlns:ds=' in sig_str
    checklist.append(("Signature com xmlns:ds=", has_xmlns_ds))
    
    # 3. Filhos da Signature com ds:
    has_ds_prefix = 'ds:SignedInfo' in sig_str
    checklist.append(("Filhos da Signature com ds:", has_ds_prefix))

# 4. evtProcTrab tem Id
has_id = evt_id is not None
checklist.append(("evtProcTrab tem atributo Id", has_id))

print()
for check, result in checklist:
    status = "✅" if result else "❌"
    print(f"{status} {check}: {result}")

print("\n" + "=" * 70)
