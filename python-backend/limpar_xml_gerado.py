#!/usr/bin/env python3
"""
Limpar apenas XML gerado do draft (forçar regeneração)
"""

from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

print("🧹 Limpando XML gerado...")

# Buscar drafts com XML gerado
result = collection.update_many(
    {"formData.xmlGerado": {"$exists": True}},
    {
        "$unset": {"formData.xmlGerado": ""},
        "$set": {"status": "draft"}
    }
)

print(f"✅ {result.modified_count} draft(s) limpos")
print(f"📋 XML será regenerado no próximo 'Gerar XML'")
