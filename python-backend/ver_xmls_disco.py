"""
Ver caminhos dos XMLs e ler os arquivos
"""
from pymongo import MongoClient
from bson import ObjectId
import os

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

# Buscar draft específico
draft_id = '698126d0b732213a214e44de'
draft = collection.find_one({'_id': draft_id})

if not draft:
    try:
        draft = collection.find_one({'_id': ObjectId(draft_id)})
    except:
        pass

if draft:
    print(f"📋 Draft: {draft.get('_id')}")
    print(f"Status: {draft.get('status', 'N/A')}\n")
    
    # Verificar caminhos
    xml_path = draft.get('xml_path', 'N/A')
    xml_raw_path = draft.get('xml_raw_path', 'N/A')
    
    print(f"📁 Caminhos dos XMLs:")
    print(f"  xml_path (assinado): {xml_path}")
    print(f"  xml_raw_path (gerado): {xml_raw_path}\n")
    
    # Verificar se os arquivos existem
    for nome, caminho in [('XML Assinado', xml_path), ('XML Gerado', xml_raw_path)]:
        if caminho != 'N/A' and os.path.exists(caminho):
            tamanho = os.path.getsize(caminho)
            print(f"✅ {nome}: existe ({tamanho} bytes)")
            
            # Ler e analisar
            with open(caminho, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            # Procurar IDs
            import re
            id_evento = re.search(r'<evento\s+Id="([^"]+)"', conteudo)
            if id_evento:
                evento_id = id_evento.group(1)
                print(f"   🔍 ID do <evento>: {evento_id}")
                print(f"      Tamanho: {len(evento_id)} caracteres")
                if len(evento_id) > 36:
                    print(f"      ❌ EXCEDE 36 chars em {len(evento_id) - 36}!")
            
            id_interno = re.search(r'<evtProcTrab\s+Id="([^"]+)"', conteudo)
            if id_interno:
                interno_id = id_interno.group(1)
                print(f"   🔍 ID do <evtProcTrab>: {interno_id}")
                print(f"      Tamanho: {len(interno_id)} caracteres")
            
            print(f"\n   📄 Primeiras 30 linhas:")
            for i, linha in enumerate(conteudo.split('\n')[:30], 1):
                print(f"   {i:3d}: {linha}")
            print()
        elif caminho != 'N/A':
            print(f"❌ {nome}: arquivo não encontrado em {caminho}\n")
else:
    print("❌ Draft não encontrado!")
