"""
Ver detalhes completos do draft específico
"""
from pymongo import MongoClient
from bson import ObjectId
import json

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

# Buscar draft específico - tentar como string e como ObjectId
draft_id = '698126d0b732213a214e44de'
draft = collection.find_one({'_id': draft_id})

if not draft:
    try:
        draft = collection.find_one({'_id': ObjectId(draft_id)})
    except:
        pass

if draft:
    print(f"\n📋 Draft: {draft['_id']}")
    print(f"Status: {draft.get('status', 'N/A')}")
    
    # Retorno eSocial
    print(f"\n📤 Retorno eSocial:")
    retorno = draft.get('retorno_esocial', {})
    print(json.dumps(retorno, indent=2, ensure_ascii=False))
    
    # Verificar XML assinado
    if 'xml_assinado' in draft:
        xml = draft['xml_assinado']
        print(f"\n📝 XML assinado: {len(xml)} bytes")
        
        # Procurar IDs
        import re
        
        # ID do evento no lote
        id_match = re.search(r'<evento\s+Id="([^"]+)"', xml)
        if id_match:
            evento_id = id_match.group(1)
            print(f"\n🔍 ID do <evento> no lote:")
            print(f"   Valor: {evento_id}")
            print(f"   Tamanho: {len(evento_id)} caracteres")
            if len(evento_id) > 36:
                print(f"   ❌ EXCEDE o limite de 36 caracteres em {len(evento_id) - 36} chars!")
        
        # ID interno do evtProcTrab
        id_interno_match = re.search(r'<evtProcTrab\s+Id="([^"]+)"', xml)
        if id_interno_match:
            id_interno = id_interno_match.group(1)
            print(f"\n🔍 ID interno do <evtProcTrab>:")
            print(f"   Valor: {id_interno}")
            print(f"   Tamanho: {len(id_interno)} caracteres")
        
        # Mostrar primeiras linhas do XML
        print(f"\n📄 Primeiras linhas do XML:")
        print(xml[:800])
    else:
        print("\n⚠️ Sem XML assinado!")
else:
    print("Draft não encontrado!")
