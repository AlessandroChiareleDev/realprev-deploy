"""
Script rápido para deletar TODOS os drafts S-2500
"""
from mongodb_config import get_sync_db

db = get_sync_db()

# Listar
drafts = list(db.s2500_drafts.find())
print(f"\n📊 Total de drafts: {len(drafts)}")

if len(drafts) > 0:
    print("\n📋 DRAFTS EXISTENTES:")
    for d in drafts:
        print(f"  - ID: {d['_id']}, CPF: {d.get('cpfTrab')}, Status: {d.get('status')}")
    
    print(f"\n⚠️  DELETANDO {len(drafts)} draft(s)...")
    result = db.s2500_drafts.delete_many({})
    print(f"✅ {result.deleted_count} draft(s) deletado(s)!")
else:
    print("❌ Nenhum draft encontrado")
