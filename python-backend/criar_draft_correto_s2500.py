# -*- coding: utf-8 -*-
"""
Script para criar um draft S-2500 com DADOS RECOMENDADOS para teste em HOMOLOGACAO
Estrutura ANINHADA conforme esperado pelo xml_generator
"""

import pymongo
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Conectar MongoDB
mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["esocial_system"]
collection = db["s2500_drafts"]

# DADOS RECOMENDADOS PARA HOMOLOGACAO
# CNPJ e CPF REAIS + Processo FICTICIO bem formatado
# Estrutura ANINHADA conforme esperado pelo xml_generator
dados_ficticios = {
    "userId": "teste_homologacao",
    "formData": {
        # ideEvento (aninhado)
        "ideEvento": {
            "indRetif": "1",
            "tpAmb": "2",
            "procEmi": "1",
            "verProc": "1.0.0"
        },
        
        # ideEmpregador (aninhado)
        "ideEmpregador": {
            "tpInsc": "1",
            "nrInsc": "33890542"
        },
        
        # infoProcesso (aninhado)
        "infoProcesso": {
            "origem": "1",
            "nrProcTrab": "00000019920265090001",
            "tpTrib": "1",
            "obsProcTrab": "TESTE HOMOLOGACAO PRODUCAO RESTRITA - PROCESSO FICTICIO PARA VALIDACAO TECNICA",
            "dadosCompl": {
                "infoProcJud": {
                    "dtSent": "2026-01-15",
                    "ufVara": "SP",
                    "codMunic": "3550308",
                    "idVara": "0001"
                }
            }
        },
        
        # ideTrab (aninhado)
        "ideTrab": {
            "cpfTrab": "09332337870",
            "nmTrab": "CYNTHIA MORAES DE CARVALHO",
            "dtNascto": "1980-01-01"
        },
        
        # infoContr (aninhado)
        "infoContr": {
            "tpContr": "1",
            "indContr": "S",
            "dtAdmOrig": "2025-01-01",
            "indReint": "N",
            "indCateg": "N",
            "indNatAtiv": "N",
            "indMotDeslig": "N",
            "matricula": "123456",
            "codCateg": "101",
            
            # ideEstab (DICIONARIO, nao lista)
            "ideEstab": {
                "tpInsc": "1",
                "nrInsc": "33890542000136",
                
                # infoVlr (aninhado)
                "infoVlr": {
                    "compIni": "2025-01",
                    "compFim": "2025-12",
                    "indReperc": "1",
                    "infoPerApur": [{
                        "perRef": "2025-12",
                        "vrBcCpMensal": "1320.00",
                        "vrBcCp13": "0",
                        "vrBcFGTSProcTrab": "0",
                        "vrBcFGTSGuia": "0",
                        "pagFGTSProcTrab": "0"
                    }]
                }
            }
        }
    },
    "status": "draft",
    "createdAt": datetime.now(),
    "updatedAt": datetime.now()
}

# Limpar drafts anteriores de teste
print("Limpando drafts de teste anteriores...")
collection.delete_many({"userId": "teste_homologacao"})

# Inserir novo draft
print("Criando draft com dados RECOMENDADOS...")
result = collection.insert_one(dados_ficticios)
draft_id = str(result.inserted_id)

print(f"""
Draft criado com sucesso!

DADOS RECOMENDADOS PARA HOMOLOGACAO:

ESTRATEGIA: Dados REAIS + Processo FICTICIO
(Producao Restrita aceita dados reais sem efeitos juridicos)

Empregador:
   CNPJ: 33.890.542/0001-36 (REAL - ambiente seguro)

Processo:
   Numero: 0000001-99.2026.5.09.0001 (FICTICIO bem formatado)
   Vara: 1a Vara do Trabalho de Sao Paulo/SP
   Data Sentenca: 15/01/2026

Trabalhador:
   CPF: 093.323.378-70 (REAL - Cynthia - certificado)
   Nome: CYNTHIA MORAES DE CARVALHO
   Matricula: 123456

Periodo:
   Competencia: 2025-12
   Base Calculo: R$ 1.320,00

Draft ID: {draft_id}

PROXIMOS PASSOS:

1. Executar teste completo:
   py testar_workflow_completo.py

Ambiente: HOMOLOGACAO (tpAmb=2) - Producao Restrita
Dados reais em ambiente SEM efeitos juridicos
Processo ficticio: numero baixo + ano atual + vara comum SP
""")
