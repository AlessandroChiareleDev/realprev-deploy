import pymongo, os, json
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()
client = pymongo.MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017/'))
db = client['esocial_system']
draft = db.s2500_drafts.find_one({'_id': ObjectId('698126d0b732213a214e44de')})

if draft:
    fd = draft.get('formData', {})
    print("="*80)
    print("STATUS DO ULTIMO ENVIO")
    print("="*80)
    print(f"\nProtocolo: {fd.get('protocoloEnvio', 'N/A')}")
    print(f"Status eSocial: {fd.get('statusEsocial', 'N/A')}")
    
    retorno = fd.get('esocialReturn', {})
    if retorno:
        print("\nRetorno eSocial:")
        print(json.dumps(retorno, indent=2, ensure_ascii=False))
    else:
        print("\nRetorno: Ainda nao processado ou nao enviado")
    
    s5501 = fd.get('s5501Retorno', {})
    if s5501:
        print("\nS-5501 Retorno:")
        print(json.dumps(s5501, indent=2, ensure_ascii=False))
else:
    print("Draft nao encontrado")

client.close()
