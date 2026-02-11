# -*- coding: utf-8 -*-
"""
Extrair detalhes completos da ultima rejeicao do eSocial
"""

import pymongo
from datetime import datetime
import os
from dotenv import load_dotenv
from bson import ObjectId
import json

load_dotenv()

mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["esocial_system"]
collection = db["s2500_drafts"]

draft_id = "698126d0b732213a214e44de"
draft = collection.find_one({"_id": ObjectId(draft_id)})

if draft and "formData" in draft:
    form_data = draft["formData"]
    
    print("="*80)
    print("DETALHES DA REJEICAO ESOCIAL")
    print("="*80)
    
    # Protocolo
    protocolo = form_data.get("protocoloEnvio")
    if protocolo:
        print(f"\nProtocolo: {protocolo}")
    
    # S-5501 Retorno
    s5501 = form_data.get("s5501Retorno")
    if s5501:
        print("\n S-5501 RETORNO:")
        print(json.dumps(s5501, indent=2, ensure_ascii=False))
    
    # Status eSocial
    status_esocial = form_data.get("statusEsocial")
    if status_esocial:
        print(f"\nStatus eSocial: {status_esocial}")
    
    # Retorno eSocial
    retorno = form_data.get("esocialReturn")
    if retorno:
        print("\n RETORNO ESOCIAL:")
        print(json.dumps(retorno, indent=2, ensure_ascii=False))
    
    # Buscar arquivos XML de retorno
    print("\n" + "="*80)
    print("VERIFICANDO ARQUIVOS DE RETORNO...")
    print("="*80)
    
    import glob
    from pathlib import Path
    
    # Buscar arquivos S-5501
    s5501_files = sorted(
        Path("C:/Dev/Projeto/python-backend/Repositorio_XML/S5501").glob("*.xml"),
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )
    
    if s5501_files:
        print(f"\nUltimo S-5501: {s5501_files[0].name}")
        with open(s5501_files[0], 'r', encoding='utf-8') as f:
            content = f.read()
            # Extrair ocorrencias/erros
            if '<ocorrencias>' in content or '<ocorrencia>' in content:
                print("\n OCORRENCIAS ENCONTRADAS:")
                import re
                codigos = re.findall(r'<codigo>(\d+)</codigo>', content)
                descricoes = re.findall(r'<descricao>(.*?)</descricao>', content)
                localizacoes = re.findall(r'<localizacao>(.*?)</localizacao>', content)
                
                for i in range(len(codigos)):
                    print(f"\n  Codigo: {codigos[i]}")
                    if i < len(descricoes):
                        print(f"  Descricao: {descricoes[i]}")
                    if i < len(localizacoes):
                        print(f"  Localizacao: {localizacoes[i]}")
    else:
        print("\nNenhum arquivo S-5501 encontrado ainda")
        print("O processamento pode estar pendente ou foi rejeitado antes de gerar S-5501")
    
else:
    print("Draft nao encontrado ou sem dados de retorno")

client.close()
