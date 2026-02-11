#!/usr/bin/env python3
"""
Ver último erro S-2500 do MongoDB
"""

from pymongo import MongoClient
import json
from datetime import datetime

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

print("🔍 Buscando último draft S-2500...")

# Buscar último draft (qualquer status)
draft = collection.find_one({}, sort=[('updatedAt', -1)])

if not draft:
    print("❌ Nenhum draft encontrado!")
    exit()

print(f"\n📋 DRAFT ID: {draft['_id']}")
print(f"📅 Atualizado em: {draft.get('updatedAt', 'N/A')}")
print(f"🔖 Status: {draft.get('status', 'N/A')}")

cpf = draft.get('formData', {}).get('cpfTrab', 'N/A')
print(f"👤 CPF: {cpf}")

# Verificar campos de erro
campos_erro = ['error', 'send_error', 'descricao_resposta']
encontrou_erro = False

for campo in campos_erro:
    if campo in draft and draft[campo]:
        print(f"\n{'='*60}")
        print(f"🔴 {campo.upper()}:")
        print(f"{'='*60}")
        
        if isinstance(draft[campo], dict):
            print(json.dumps(draft[campo], indent=2, ensure_ascii=False))
        else:
            print(draft[campo])
        
        encontrou_erro = True

if not encontrou_erro:
    print("\n✅ Nenhum erro registrado")

# Mostrar protocolo se houver
if 'protocolo' in draft:
    print(f"\n📜 Protocolo: {draft['protocolo']}")

if 'dh_recepcao' in draft:
    print(f"🕐 DH Recepção: {draft['dh_recepcao']}")

