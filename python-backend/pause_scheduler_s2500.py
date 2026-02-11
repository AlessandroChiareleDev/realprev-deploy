"""
Script para pausar temporariamente o Scheduler S-2500
Execute: py pause_scheduler_s2500.py
"""

import requests
import json

# URL do backend
BASE_URL = "http://localhost:8001"

def pause_scheduler():
    """Pausa o scheduler S-2500"""
    try:
        # Tentar endpoint de status primeiro
        response = requests.get(f"{BASE_URL}/api/s2500/scheduler/status")
        
        if response.status_code == 200:
            status = response.json()
            print(f"📊 Status atual do Scheduler S-2500:")
            print(json.dumps(status, indent=2, ensure_ascii=False))
            
            if status.get("running"):
                print("\n⚠️ Scheduler está ATIVO")
                print("💡 Para pausar, modifique o arquivo scheduler_s2500.py")
                print("   Altere a variável SCHEDULER_ENABLED = False")
            else:
                print("\n✅ Scheduler já está PAUSADO")
        else:
            print(f"❌ Erro ao consultar status: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Backend não está rodando em http://localhost:8001")
        print("   Inicie com: py main.py")
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    pause_scheduler()
