"""
Testar geração de XML para o draft
"""
import requests

BASE_URL = "http://localhost:8001"
DRAFT_ID = "698126d0b732213a214e44de"

# Login
print("🔐 Fazendo login...")
response = requests.post(
    f"{BASE_URL}/token",
    data={"username": "teste_s2500", "password": "Teste@123"}
)
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print(f"✅ Token obtido\n")

# Gerar XML
print(f"📝 Gerando XML para draft {DRAFT_ID}...")
response = requests.post(
    f"{BASE_URL}/api/s2500/generate/{DRAFT_ID}",
    headers=headers
)

print(f"Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"✅ Sucesso!")
    print(f"Mensagem: {data.get('message', 'N/A')}")
    
    # Verificar se tem XML
    if 'xml' in data:
        xml_content = data['xml']
        print(f"\n📄 XML gerado ({len(xml_content)} bytes)")
        print(f"\nPrimeiros 500 caracteres:")
        print(xml_content[:500])
        
        # Procurar ID do evento
        import re
        id_match = re.search(r'<evtProcTrab\s+Id="([^"]+)"', xml_content)
        if id_match:
            print(f"\n🔍 ID do evtProcTrab: {id_match.group(1)}")
            print(f"   Tamanho: {len(id_match.group(1))} caracteres")
    else:
        print("⚠️ Resposta não contém XML")
        print(f"Resposta completa: {data}")
else:
    print(f"❌ Erro: {response.text}")
