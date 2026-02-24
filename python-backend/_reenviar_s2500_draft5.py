"""Reenviar S-2500 draft 5 via API do sistema (generate -> sign -> send)"""
import requests
import json

BASE = "http://localhost:8001"
DRAFT_ID = 5

# 1. Login
print("=== 1. LOGIN ===")
resp = requests.post(f"{BASE}/token", data={"username": "Lobo", "password": "senha123"})
if resp.status_code != 200:
    print(f"ERRO login: {resp.status_code} {resp.text}")
    exit(1)
token = resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print(f"Token OK")

# 2. Generate XML
print(f"\n=== 2. GENERATE XML (draft {DRAFT_ID}) ===")
resp = requests.post(f"{BASE}/api/s2500/generate/{DRAFT_ID}", headers=headers)
print(f"Status: {resp.status_code}")
if resp.status_code == 200:
    data = resp.json()
    print(f"  xml_path: {data.get('xml_path', 'N/A')}")
    print(f"  status: {data.get('status', 'N/A')}")
else:
    print(f"  ERRO: {resp.text[:500]}")
    exit(1)

# 3. Sign XML
print(f"\n=== 3. SIGN XML (draft {DRAFT_ID}) ===")
resp = requests.post(f"{BASE}/api/s2500/sign/{DRAFT_ID}", headers=headers)
print(f"Status: {resp.status_code}")
if resp.status_code == 200:
    data = resp.json()
    print(f"  xml_path: {data.get('xml_path', 'N/A')}")
    print(f"  status: {data.get('status', 'N/A')}")
else:
    print(f"  ERRO: {resp.text[:500]}")
    exit(1)

# 4. Send to eSocial
print(f"\n=== 4. SEND S-2500 (draft {DRAFT_ID}) ===")
resp = requests.post(
    f"{BASE}/api/s2500/send/{DRAFT_ID}",
    headers=headers,
    data={"ambiente": "producao_restrita"}
)
print(f"Status: {resp.status_code}")
data = resp.json()
print(json.dumps(data, indent=2, ensure_ascii=False))

protocolo = data.get("protocolo")
if protocolo:
    print(f"\nProtocolo: {protocolo}")
    
    # 5. Consultar resultado
    import time
    print(f"\n=== 5. CONSULTANDO (aguardando 10s) ===")
    time.sleep(10)
    resp = requests.get(f"{BASE}/api/s2500/consultar/{DRAFT_ID}", headers=headers)
    print(f"Status: {resp.status_code}")
    cdata = resp.json()
    print(json.dumps(cdata, indent=2, ensure_ascii=False))
else:
    print("\nSem protocolo - verificar erro acima")
