"""
Ver estrutura completa do draft para debug
"""

import pymongo
import os
from dotenv import load_dotenv
import json
from bson import ObjectId

load_dotenv()

mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["esocial_system"]
collection = db["s2500_drafts"]

draft_id = "698123b9ce3498843e829ea7"
draft = collection.find_one({"_id": ObjectId(draft_id)})

if draft:
    print("="*80)
    print("ESTRUTURA DO DRAFT")
    print("="*80)
    
    form_data = draft.get("formData", {})
    
    print("\n📋 Campos principais:")
    print(f"  tpInsc: {form_data.get('tpInsc')}")
    print(f"  nrInsc: {form_data.get('nrInsc')}")
    print(f"  cpfTrab: {form_data.get('cpfTrab')}")
    print(f"  nrProcTrab: {form_data.get('nrProcTrab')}")
    print(f"  tpAmb: {form_data.get('tpAmb')}")
    
    print("\n📦 Campos completos formData:")
    for key, value in form_data.items():
        if key not in ['xmlGerado', 'xmlAssinado', 'esocialReturn']:
            print(f"  {key}: {value}")
    
else:
    print("❌ Draft não encontrado")

client.close()
