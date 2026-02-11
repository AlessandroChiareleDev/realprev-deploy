"""
Listar todos os drafts S-2500
"""
from pymongo import MongoClient
from datetime import datetime

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

drafts = list(collection.find().sort('updated_at', -1).limit(5))

print(f"\n📋 Total de drafts: {collection.count_documents({})}")
print(f"\n📝 Últimos 5 drafts:\n")

for draft in drafts:
    print(f"ID: {draft['_id']}")
    print(f"  Status: {draft.get('status', 'N/A')}")
    print(f"  Protocolo: {draft.get('protocolo_esocial', 'N/A')}")
    print(f"  Criado: {draft.get('created_at', 'N/A')}")
    print(f"  Atualizado: {draft.get('updated_at', 'N/A')}")
    
    # Verificar se tem XML assinado
    if 'xml_assinado' in draft:
        xml = draft['xml_assinado']
        print(f"  XML assinado: {len(xml)} bytes")
        
        # Procurar pelo ID do evento
        import re
        id_match = re.search(r'<evento\s+Id="([^"]+)"', xml)
        if id_match:
            evento_id = id_match.group(1)
            print(f"  ID do evento: {evento_id} ({len(evento_id)} chars)")
    
    # Verificar retorno eSocial
    retorno = draft.get('retorno_esocial', {})
    if retorno:
        print(f"  Retorno eSocial:")
        print(f"    Sucesso: {retorno.get('sucesso', False)}")
        if 'erro' in retorno:
            print(f"    Erro: {retorno['erro']}")
    
    print()
