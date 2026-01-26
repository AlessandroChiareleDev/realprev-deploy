#!/usr/bin/env python3
"""Script para atualizar status dos drafts S-2500 que têm XML gerado"""

from pymongo import MongoClient

def main():
    c = MongoClient('mongodb://mongodb:27017')
    db = c['esocial_system']
    
    # Atualizar drafts que têm XML para status 'generated'
    result = db['s2500_drafts'].update_many(
        {'formData.xmlGerado': {'$exists': True}, 'status': 'draft'},
        {'$set': {'status': 'generated'}}
    )
    
    print(f'Drafts atualizados: {result.modified_count}')
    
    # Verificar
    drafts = list(db['s2500_drafts'].find({}, {'_id': 1, 'status': 1}))
    for d in drafts:
        print(f"{str(d['_id'])[-8:]} | Status: {d.get('status', 'N/A')}")

if __name__ == '__main__':
    main()
