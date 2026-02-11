"""
Script para extrair detalhes do erro 402 do MongoDB
"""

import pymongo
import os
from dotenv import load_dotenv
import json

load_dotenv()

# Conectar MongoDB
mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["esocial_system"]
collection = db["s2500_drafts"]

# Buscar draft mais recente
from bson import ObjectId

draft_id = "698123b9ce3498843e829ea7"
draft = collection.find_one({"_id": ObjectId(draft_id)})

if draft and "formData" in draft:
    print("="*80)
    print("DETALHES DO ERRO 402")
    print("="*80)
    
    # S-5501 Retorno
    s5501 = draft["formData"].get("s5501Retorno")
    if s5501:
        print("\n📄 S-5501 RETORNO:")
        print(json.dumps(s5501, indent=2, ensure_ascii=False))
    
    # eSocial Return
    esocial_return = draft["formData"].get("esocialReturn")
    if esocial_return:
        print("\n📤 ESOCIAL RETURN:")
        print(json.dumps(esocial_return, indent=2, ensure_ascii=False))
    
    # Protocolo de envio
    protocol = draft["formData"].get("protocoloEnvio")
    if protocol:
        print(f"\n🔢 Protocolo: {protocol}")
        
else:
    print("❌ Draft não encontrado ou sem dados de retorno")

client.close()
