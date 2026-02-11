from pymongo import MongoClient
import json

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']

print("\n=== LISTANDO TODOS OS S-2500 ===\n")

# Buscar todos os documentos
docs = list(db.s2500_drafts.find({}).sort('createdAt', -1).limit(10))

for i, doc in enumerate(docs, 1):
    print(f"\n{i}. ID: {doc['_id']}")
    print(f"   CPF: {doc.get('cpfTrab', 'N/A')}")
    print(f"   Processo: {doc.get('nrProcTrab', 'N/A')}")
    print(f"   Status: {doc.get('status', 'SEM CAMPO STATUS')}")
    print(f"   Campos disponíveis: {list(doc.keys())}")

print("\n\n=== DELETANDO TODOS OS REGISTROS (TESTE) ===\n")

# Perguntar confirmação
total = db.s2500_drafts.count_documents({})
print(f"Total de registros na coleção s2500_drafts: {total}")

confirma = input("\nDeseja deletar TODOS os registros? (sim/não): ")

if confirma.lower() == 'sim':
    result = db.s2500_drafts.delete_many({})
    print(f"\n✅ DELETADOS: {result.deleted_count} registros")
else:
    print("\n❌ Operação cancelada")
