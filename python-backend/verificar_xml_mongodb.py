"""
Verificar se o XML foi salvo no MongoDB após geração
"""
from pymongo import MongoClient
from bson import ObjectId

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
    print(f"Status: {draft.get('status', 'N/A')}")
    
    # Verificar campos de XML
    campos_xml = ['xml_gerado', 'xml_assinado', 'xml_original', 'xml']
    
    print(f"\n🔍 Campos de XML no draft:")
    for campo in campos_xml:
        if campo in draft:
            valor = draft[campo]
            if isinstance(valor, str):
                print(f"  ✅ {campo}: {len(valor)} bytes")
                
                # Se for XML, procurar IDs
                if '<' in valor[:100]:
                    import re
                    id_evento = re.search(r'<evento\s+Id="([^"]+)"', valor)
                    if id_evento:
                        print(f"      ID do evento: {id_evento.group(1)} ({len(id_evento.group(1))} chars)")
                    
                    id_interno = re.search(r'<evtProcTrab\s+Id="([^"]+)"', valor)
                    if id_interno:
                        print(f"      ID interno: {id_interno.group(1)} ({len(id_interno.group(1))} chars)")
                        
                    # Mostrar primeiras linhas
                    print(f"\n      Primeiras 500 chars:")
                    print(f"      {valor[:500]}")
            else:
                print(f"  ℹ️  {campo}: {type(valor)}")
        else:
            print(f"  ❌ {campo}: não existe")
    
    # Listar todos os campos do draft
    print(f"\n📝 Todos os campos do draft:")
    for key in draft.keys():
        if key not in ['_id', 'formData', 'xml_gerado', 'xml_assinado']:
            print(f"  - {key}: {type(draft[key])}")
else:
    print("❌ Draft não encontrado!")
