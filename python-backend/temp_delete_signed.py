from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_db']

# Deletar registros com status 'generated'
result = db.s2500_drafts.delete_many({'status': 'generated'})

print(f"\n✅ DELETADOS: {result.deleted_count} registros com status 'generated'\n")
