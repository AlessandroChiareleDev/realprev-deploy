# -*- coding: utf-8 -*-
"""
Draft baseado no XML REAL que JA FUNCIONOU em producao
Processo: 0000755-10.2025.5.08.0128
"""

import pymongo
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["esocial_system"]
collection = db["s2500_drafts"]

# DADOS REAIS DO PROCESSO QUE JA FUNCIONOU EM PRODUCAO
dados_reais = {
    "userId": "teste_homologacao",
    "formData": {
        "ideEvento": {
            "indRetif": "1",
            "tpAmb": "2",  # Homologacao
            "procEmi": "3",
            "verProc": "Web.Servicos"
        },
        
        "ideEmpregador": {
            "tpInsc": "1",
            "nrInsc": "33890542"
        },
        
        "infoProcesso": {
            "origem": "1",
            "nrProcTrab": "00007551020255080128",
            "obsProcTrab": "CONCILIACAO: TRANSVICON TRANSPORTES VITORIA DA CONQUISTA LTDA pagara a reclamante, em troca de quitacao do postulado na inicial, a quantia liquida de R$ 30.000,00, em seis parcelas iguais de R$ 5.000,00.",
            "dadosCompl": {
                "infoProcJud": {
                    "dtSent": "2025-10-09",
                    "ufVara": "PA",
                    "codMunic": "1504208",
                    "idVara": "0003"
                }
            }
        },
        
        "ideTrab": {
            "cpfTrab": "89259378249",
            "nmTrab": "DENIS DAFERSON LIMA BARBOSA",
            "dtNascto": "1986-03-12"
        },
        
        "infoContr": {
            "tpContr": "1",
            "indContr": "S",
            "dtAdmOrig": "2023-08-09",
            "indReint": "N",
            "indCateg": "N",
            "indNatAtiv": "N",
            "indMotDeslig": "N",
            "matricula": "1303745",
            "codCateg": "101",
            
            "ideEstab": {
                "tpInsc": "1",
                "nrInsc": "33890542000136",
                
                "infoVlr": {
                    "compIni": "2023-08",
                    "compFim": "2025-04",
                    "indReperc": "1",
                    "infoPerApur": [
                        {"perRef": "2023-08", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2023-09", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2023-10", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2023-11", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2023-12", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-01", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-02", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-03", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-04", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-05", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-06", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-07", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-08", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-09", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-10", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-11", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2024-12", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2025-01", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2025-02", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2025-03", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"},
                        {"perRef": "2025-04", "vrBcCpMensal": "196.09", "vrBcCp13": "0", "vrBcFGTSProcTrab": "0"}
                    ]
                }
            }
        }
    },
    "status": "draft",
    "createdAt": datetime.now(),
    "updatedAt": datetime.now()
}

print("Limpando drafts anteriores...")
collection.delete_many({"userId": "teste_homologacao"})

print("Criando draft com DADOS REAIS que ja funcionaram...")
result = collection.insert_one(dados_reais)
draft_id = str(result.inserted_id)

print(f"""
Draft criado com DADOS REAIS!

Processo: 0000755-10.2025.5.08.0128 (JA EXISTE EM PRODUCAO)
CNPJ: 33.890.542/0001-36
CPF: 892.593.782-49 (DENIS DAFERSON LIMA BARBOSA)
Vara: 3a Vara de Canaa dos Carajas/PA

Draft ID: {draft_id}

NOTA: Este processo JA FOI enviado em PRODUCAO (tpAmb=1).
      Enviando para HOMOLOGACAO (tpAmb=2) para testar workflow tecnico.
      
Execute: py testar_workflow_completo.py
""")
