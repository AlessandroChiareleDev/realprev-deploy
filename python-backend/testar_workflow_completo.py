"""
Script para testar WORKFLOW COMPLETO S-2500 com dados fictícios
Executa: Login → Gerar → Assinar → Enviar para Homologação
"""

import requests
import json
import time

BASE_URL = "http://localhost:8001/api/s2500"
LOGIN_URL = "http://localhost:8001/token"
REGISTER_URL = "http://localhost:8001/register"
DRAFT_ID = "698126d0b732213a214e44de"  # Dados REAIS que ja funcionaram em producao

# Credenciais de teste (criar usuário se não existir)
TEST_USER = {
    "username": "teste_s2500",
    "password": "Teste@123"
}

# Token de autenticação (será preenchido após login)
AUTH_TOKEN = None

def print_separator():
    print("\n" + "="*80 + "\n")

def login():
    """Fazer login e obter token JWT"""
    print("🔐 Fazendo login...")
    print_separator()
    
    # OAuth2 usa form data, não JSON
    data = {
        "username": TEST_USER["username"],
        "password": TEST_USER["password"]
    }
    
    response = requests.post(LOGIN_URL, data=data)
    
    if response.status_code == 200:
        token_data = response.json()
        token = token_data.get("access_token")
        print(f"✅ Login realizado com sucesso!")
        print(f"Usuário: {TEST_USER['username']}")
        return token
    else:
        print(f"❌ Erro no login: {response.status_code}")
        print(f"Resposta: {response.text}")
        print("\n⚠️ Se o usuário não existe, será criado automaticamente...")
        
        # Tentar criar usuário
        return create_user()

def create_user():
    """Criar usuário de teste"""
    print("\n📝 Criando usuário de teste...")
    
    # Endpoint /register usa form data
    data = {
        "username": TEST_USER["username"],
        "password": TEST_USER["password"]
    }
    
    response = requests.post(REGISTER_URL, data=data)
    
    if response.status_code in [200, 201]:
        print("✅ Usuário criado com sucesso!")
        # Fazer login novamente
        time.sleep(1)
        return login()
    else:
        print(f"❌ Erro ao criar usuário: {response.text}")
        return None

def get_headers():
    """Retorna headers com token de autenticação"""
    if not AUTH_TOKEN:
        raise Exception("Token de autenticação não disponível")
    
    return {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }

def test_generate():
    """Passo 1: Gerar XML"""
    print("📝 PASSO 1: Gerando XML...")
    print_separator()
    
    url = f"{BASE_URL}/generate/{DRAFT_ID}"
    response = requests.post(url, headers=get_headers())
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ XML gerado com sucesso!")
        print(f"Tamanho: {len(data.get('xml', ''))} caracteres")
        return True
    else:
        print(f"❌ Erro: {response.text}")
        return False

def test_sign():
    """Passo 2: Assinar XML"""
    print("🔐 PASSO 2: Assinando XML...")
    print_separator()
    
    url = f"{BASE_URL}/sign/{DRAFT_ID}"
    response = requests.post(url, headers=get_headers())
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ XML assinado com sucesso!")
        print(f"Certificado: {data.get('certificate_cn', 'N/A')}")
        return True
    else:
        print(f"❌ Erro: {response.text}")
        return False

def test_send():
    """Passo 3: Enviar para eSocial Homologação"""
    print("🚀 PASSO 3: Enviando para eSocial (HOMOLOGAÇÃO)...")
    print_separator()
    
    url = f"{BASE_URL}/send/{DRAFT_ID}"
    response = requests.post(url, headers=get_headers())
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Enviado com sucesso!")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        # Verificar status do lote
        if data.get('status') == 'success':
            print("\n🎉 LOTE ACEITO PELO ESOCIAL!")
            print(f"Protocolo: {data.get('protocol')}")
        else:
            print("\n⚠️ LOTE REJEITADO")
            errors = data.get('errors', [])
            if errors:
                print("\nErros encontrados:")
                for error in errors:
                    print(f"  - Código {error.get('code')}: {error.get('description')}")
        
        return data
    else:
        print(f"❌ Erro na requisição: {response.text}")
        return None

def main():
    global AUTH_TOKEN
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║  TESTE COMPLETO S-2500 - PRODUÇÃO RESTRITA (HOMOLOGAÇÃO)      ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    print(f"Draft ID: {DRAFT_ID}")
    print("Ambiente: PRODUÇÃO RESTRITA (tpAmb=2)")
    print("")
    print("📊 ESTRATÉGIA: Dados REAIS + Processo FICTÍCIO")
    print("   (Produção Restrita: sem efeitos jurídicos)")
    print("")
    print("Processo: 0000001-99.2026.5.09.0001 (FICTÍCIO)")
    print("CNPJ: 33.890.542/0001-36 (REAL - seguro)")
    print("CPF: 093.323.378-70 (REAL - Cynthia)")
    print("Vara: 1ª Vara SP/SP (comum)")
    
    print_separator()
    
    # Passo 0: Login
    AUTH_TOKEN = login()
    if not AUTH_TOKEN:
        print("\n❌ Não foi possível autenticar. Abortando...")
        return
    
    print_separator()
    input("⏸️  Pressione ENTER para iniciar o teste...")
    
    # Passo 1: Gerar
    if not test_generate():
        print("\n❌ Falha na geração do XML. Abortando...")
        return
    
    time.sleep(1)
    
    # Passo 2: Assinar
    if not test_sign():
        print("\n❌ Falha na assinatura. Abortando...")
        return
    
    time.sleep(1)
    
    # Passo 3: Enviar
    result = test_send()
    
    print_separator()
    
    if result and result.get('status') == 'success':
        print("""
╔════════════════════════════════════════════════════════════════╗
║                    ✅ TESTE CONCLUÍDO COM SUCESSO!            ║
╚════════════════════════════════════════════════════════════════╝

O workflow completo funcionou:
  ✅ Geração de XML
  ✅ Assinatura digital
  ✅ Envio para eSocial Homologação
  ✅ Lote aceito pelo eSocial

Próximo passo: Aguardar processamento assíncrono e S-5501
        """)
    else:
        print("""
╔════════════════════════════════════════════════════════════════╗
║                ⚠️  TESTE CONCLUÍDO COM REJEIÇÃO               ║
╚════════════════════════════════════════════════════════════════╝

O workflow técnico funcionou, mas o eSocial rejeitou o lote.
Isso pode indicar:
  - Validação de regras de negócio
  - Dados fictícios não aceitos em homologação
  - Restrições do ambiente de teste

Verifique os erros acima para detalhes.
        """)

if __name__ == "__main__":
    main()
