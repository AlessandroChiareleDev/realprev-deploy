"""
Ver último envio S-2500 e resposta do eSocial
"""
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

# Buscar draft específico
draft = collection.find_one({'_id': '698126d0b732213a214e44de'})

if draft:
    print(f"\n📋 Draft: {draft['_id']}")
    print(f"Status: {draft.get('status', 'N/A')}")
    print(f"Protocolo: {draft.get('protocolo_esocial', 'N/A')}")
    
    retorno = draft.get('retorno_esocial', {})
    print(f"\n📤 Retorno eSocial:")
    print(f"  Sucesso: {retorno.get('sucesso', False)}")
    
    if 'erro' in retorno:
        print(f"  ❌ Erro: {retorno['erro']}")
    
    if 'ocorrencias' in retorno and retorno['ocorrencias']:
        print(f"\n  ⚠️ Ocorrências:")
        for oc in retorno['ocorrencias']:
            print(f"    - Código: {oc.get('codigo')} | Tipo: {oc.get('tipo')} | Local: {oc.get('localizacao')}")
            print(f"      Descrição: {oc.get('descricao')}")
    
    # Verificar XML assinado
    if 'xml_assinado' in draft:
        xml = draft['xml_assinado']
        # Procurar pelo ID do evento no lote
        import re
        id_match = re.search(r'<evento\s+Id="([^"]+)"', xml)
        if id_match:
            evento_id = id_match.group(1)
            print(f"\n📝 ID do <evento> no XML: {evento_id}")
            print(f"   Tamanho: {len(evento_id)} caracteres")
            if len(evento_id) > 36:
                print(f"   ❌ ERRO: ID tem {len(evento_id)} chars (máx 36)!")
        
        # Procurar pelo ID interno do evtProcTrab
        id_interno_match = re.search(r'<evtProcTrab\s+Id="([^"]+)"', xml)
        if id_interno_match:
            id_interno = id_interno_match.group(1)
            print(f"\n📝 ID do <evtProcTrab>: {id_interno}")
            print(f"   Tamanho: {len(id_interno)} caracteres")
else:
    print("Draft não encontrado!")
