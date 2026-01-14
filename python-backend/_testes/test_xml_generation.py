"""
Script de teste para o endpoint de geração de XML S-2501
"""
import requests

# URL do endpoint
url = "http://localhost:8001/api/esocial/s2501/generate"

# Dados para teste
data = {
    "cpf_trab": "83833447915",
    "processo": "1000348-86.2025.5.02.0052"
}

print("Testando geração de XML S-2501...")
print(f"CPF: {data['cpf_trab']}")
print(f"Processo: {data['processo']}")
print("\nEnviando requisição...")

try:
    response = requests.post(url, data=data)
    
    if response.status_code == 200:
        result = response.json()
        print("\n✅ XML gerado com sucesso!")
        print("="*60)
        print(f"Record ID: {result['record_id']}")
        print(f"Filename: {result['filename']}")
        print(f"Evento ID: {result['evento_id']}")
        print(f"Mensagem: {result['message']}")
        print("\n📄 Preview do XML:")
        print("="*60)
        print(result['xml_preview'])
        print("="*60)
        print(f"\n📊 Validação:")
        print(result['validacao'])
    else:
        print(f"\n❌ Erro {response.status_code}")
        print(response.json())
        
except requests.exceptions.ConnectionError:
    print("\n❌ Erro: Não foi possível conectar ao servidor.")
    print("Certifique-se de que o servidor está rodando em http://localhost:8001")
except Exception as e:
    print(f"\n❌ Erro inesperado: {e}")
