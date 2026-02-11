"""
Teste direto sem depender de servidor externo
"""
import requests
import time

BASE_URL = "http://localhost:8001"
DRAFT_ID = "698126d0b732213a214e44de"

print("🔍 Aguardando backend...")
time.sleep(3)

print("\n🔐 Testando login...")
try:
    response = requests.post(
        f"{BASE_URL}/token",
        data={"username": "teste_s2500", "password": "Teste@123"}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Token obtido: {token[:20]}...")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        print("\n📝 Testando geração de XML...")
        response = requests.post(
            f"{BASE_URL}/api/s2500/generate/{DRAFT_ID}",
            headers=headers
        )
        print(f"Status: {response.status_code}")
        print(f"Resposta: {response.text[:200]}")
        
    else:
        print(f"❌ Erro no login: {response.text}")
except Exception as e:
    print(f"❌ Erro: {e}")
