#!/usr/bin/env python3
"""
Extrair resposta XML completa do eSocial do MongoDB
"""

from pymongo import MongoClient
import json

client = MongoClient('mongodb://localhost:27017/')
db = client['esocial_system']
collection = db['s2500_drafts']

print("🔍 Buscando último draft com erro...")

# Buscar último draft com status error
draft = collection.find_one({'status': 'error'}, sort=[('updatedAt', -1)])

if not draft:
    print("❌ Nenhum draft com erro encontrado!")
    exit()

print(f"\n📋 DRAFT ID: {draft['_id']}")
print(f"🔖 Status: {draft.get('status')}")
print(f"📅 Atualizado em: {draft.get('updatedAt')}")

# Buscar resposta do eSocial
if 'response_xml' in draft:
    print("\n" + "="*80)
    print("🔴 RESPOSTA COMPLETA DO ESOCIAL (response_xml):")
    print("="*80)
    print(draft['response_xml'])
elif 'send_error' in draft:
    print("\n" + "="*80)
    print("🔴 ERRO REGISTRADO (send_error):")
    print("="*80)
    print(draft['send_error'])
else:
    print("\n❌ Nenhuma resposta XML encontrada no draft")

# Salvar em arquivo se houver resposta
if 'response_xml' in draft:
    filename = "_debug_xml/resposta_esocial_extraida.xml"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(draft['response_xml'])
    print(f"\n💾 Resposta salva em: {filename}")
