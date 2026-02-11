"""
Script para limpar o draft S-2500 e forçar regeneração
"""
from pymongo import MongoClient
from bson import ObjectId

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']

draft_id = '6980f323fe788c65b6419d81'

# Limpar campos de XML assinado/enviado
result = db['s2500_drafts'].update_one(
    {'_id': ObjectId(draft_id)},
    {
        '$unset': {
            'signed_xml': '',
            'xml_path': '',
            'signed_at': '',
            'sent_at': '',
            'protocolo': '',
            'recibo': '',
            'ocorrencias': ''
        },
        '$set': {
            'status': 'draft'
        }
    }
)

print(f"✅ Draft {draft_id} limpo!")
print(f"   Documentos modificados: {result.modified_count}")
print(f"   Agora o XML será regenerado do zero")
