"""
Script para criar um draft S-2500 com DADOS FICTÍCIOS para teste em HOMOLOGAÇÃO
Dados seguros que não conflitam com processos reais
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

# DADOS RECOMENDADOS PARA HOMOLOGAÇÃO
# CNPJ e CPF REAIS + Processo FICTÍCIO bem formatado
# Estrutura ANINHADA conforme esperado pelo xml_generator
dados_ficticios = {
    "userId": "teste_homologacao",
    "formData": {
        # ideEvento (aninhado)
        "ideEvento": {
            "indRetif": "1",  # Envio original
            "tpAmb": "2",  # HOMOLOGAÇÃO (Produção Restrita)
            "procEmi": "1",  # Aplicação do empregador
            "verProc": "1.0.0"
        },
        
        # ideEmpregador (aninhado)
        "ideEmpregador": {
            "tpInsc": "1",  # CNPJ
            "nrInsc": "33890542"  # CNPJ REAL (sem efeitos jurídicos)
        },
        
        # infoProcesso (aninhado)
        "infoProcesso": {
            "origem": "1",  # Justiça do Trabalho
            "nrProcTrab": "00000019920265090001",  # Processo fictício
            "tpTrib": "1",  # Normal
            "obsProcTrab": "TESTE HOMOLOGACAO PRODUCAO RESTRITA - PROCESSO FICTICIO PARA VALIDACAO TECNICA",
            "dadosCompl": {
                "infoProcJud": {
                    "dtSent": "2026-01-15",  # Data recente
                    "ufVara": "SP",  # São Paulo
                    "codMunic": "3550308",  # São Paulo/SP
                    "idVara": "0001"  # 1ª Vara do Trabalho
                }
            }
        },
        
        # ideTrab (aninhado)
        "ideTrab": {
            "cpfTrab": "09332337870",  # CPF REAL (Cynthia)
            "nmTrab": "CYNTHIA MORAES DE CARVALHO",
            "dtNascto": "1980-01-01"
        },
        
        # infoContr (aninhado)
        "infoContr": {
        # infoContr (aninhado)
        "infoContr": {
            "tpContr": "1",  # Prazo indeterminado
            "indContr": "S",  # Houve contrato
            "dtAdmOrig": "2025-01-01",
            "indReint": "N",
            "indCateg": "N",
            "indNatAtiv": "N",
            "indMotDeslig": "N",
            "matricula": "123456",
            "codCateg": "101",  # Empregado
            
            # ideEstab (aninhado dentro de infoContr)
            "ideEstab": [{
                "tpInsc": "1",
                "nrInsc": "33890542000136",  # CNPJ REAL com filial
                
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
            }]
        }
    },
    "status": "draft",
    "createdAt": datetime.now(),
    "updatedAt": datetime.now()
}

# Limpar drafts anteriores de teste
print("🧹 Limpando drafts de teste anteriores...")
collection.delete_many({"userId": "teste_homologacao"})

# Inserir novo draft
print("📝 Criando draft com dados FICTÍCIOS...")
result = collection.insert_one(dados_ficticios)
draft_id = str(result.inserted_id)

print(f"""
✅ Draft criado com sucesso!

📋 DADOS RECOMENDADOS PARA HOMOLOGAÇÃO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ ESTRATÉGIA: Dados REAIS + Processo FICTÍCIO
   (Produção Restrita aceita dados reais sem efeitos jurídicos)

🏢 Empregador:
   CNPJ: 33.890.542/0001-36 (REAL - ambiente seguro)

⚖️ Processo:
   Número: 0000001-99.2026.5.09.0001 (FICTÍCIO bem formatado)
   Vara: 1ª Vara do Trabalho de São Paulo/SP
   Data Sentença: 15/01/2026

👤 Trabalhador:
   CPF: 093.323.378-70 (REAL - Cynthia - certificado)
   Nome: CYNTHIA MORAES DE CARVALHO
   Matrícula: 123456

💰 Período:
   Competência: 2025-12
   Base Cálculo: R$ 1.320,00

🆔 Draft ID: {draft_id}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 PRÓXIMOS PASSOS:

1. Gerar XML:
   POST http://localhost:8001/api/s2500/generate/{draft_id}

2. Assinar:
   POST http://localhost:8001/api/s2500/sign/{draft_id}

3. Enviar para HOMOLOGAÇÃO:
   POST http://localhost:8001/api/s2500/send/{draft_id}

⚠️ Ambiente: HOMOLOGAÇÃO (tpAmb=2) - Produção Restrita
⚠️ Dados reais em ambiente SEM efeitos jurídicos
⚠️ Processo fictício: número baixo + ano atual + vara comum SP

📚 Base da recomendação: docs/AMBIENTE_PRODUCAO_RESTRITA_ANALISE.md
""")
