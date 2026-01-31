from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']

print('=== VERIFICAÇÃO DE DADOS ===\n')

print('S-2500:')
print(f'  - s2500_drafts: {db.s2500_drafts.count_documents({})} documentos')
print(f'  - s2500_worker_cache: {db.s2500_worker_cache.count_documents({})} documentos')
print(f'  - esocial_events (S-2500): {db.esocial_events.count_documents({"eventType": "S-2500"})} documentos')

print('\nS-2501:')
print(f'  - s2501_drafts: {db.s2501_drafts.count_documents({})} documentos')
print(f'  - s2501_events: {db.s2501_events.count_documents({})} documentos')

print('\nOutros:')
print(f'  - users: {db.users.count_documents({})} documentos')
print(f'  - certified_companies: {db.certified_companies.count_documents({})} documentos')

client.close()
