"""
Script de teste - Verificar se credenciais SERPRO atuais funcionam para b-Cadastros
"""
import httpx
import base64
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# Credenciais do .env
CONSUMER_KEY = os.getenv("SERPRO_CNPJ_CONSUMER_KEY")
CONSUMER_SECRET = os.getenv("SERPRO_CNPJ_SECRET")

print("=" * 60)
print("🔐 TESTE DE CREDENCIAIS SERPRO PARA b-CADASTROS")
print("=" * 60)
print(f"Consumer Key: {CONSUMER_KEY[:10]}..." if CONSUMER_KEY else "❌ Não encontrada")
print(f"Consumer Secret: {CONSUMER_SECRET[:10]}..." if CONSUMER_SECRET else "❌ Não encontrada")
print("=" * 60)

async def get_token():
    """Tenta obter token OAuth2"""
    credentials = f"{CONSUMER_KEY}:{CONSUMER_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    
    token_url = "https://gateway.apiserpro.serpro.gov.br/token"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            token_url,
            headers={
                "Authorization": f"Basic {encoded}",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            data={"grant_type": "client_credentials"}
        )
        
        print(f"\n📡 Token Request Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Token obtido! Expira em: {data.get('expires_in', '?')}s")
            return data["access_token"]
        else:
            print(f"❌ Erro: {response.text}")
            return None

async def test_caepf(token, cpf="00000002569"):
    """Testa consulta CAEPF"""
    print(f"\n🔍 Testando CAEPF com CPF de teste: {cpf}")
    
    # URLs possíveis do CAEPF
    urls = [
        f"https://gateway.apiserpro.serpro.gov.br/consulta-caepf/v1/caepf/{cpf}",
        f"https://gateway.apiserpro.serpro.gov.br/consulta-caepf-trial/v1/caepf/{cpf}",
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for url in urls:
            print(f"\n   Tentando: {url}")
            try:
                response = await client.get(
                    url,
                    headers={"Authorization": f"Bearer {token}"}
                )
                print(f"   Status: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"   ✅ SUCESSO! Resposta: {response.text[:200]}...")
                    return True
                elif response.status_code == 401:
                    print(f"   ❌ Não autorizado (credencial não tem acesso)")
                elif response.status_code == 403:
                    print(f"   ❌ Proibido (precisa contratar este serviço)")
                elif response.status_code == 404:
                    print(f"   ⚠️ CPF não encontrado (mas API funcionou!)")
                    return True  # API funcionou, só não achou o CPF
                else:
                    print(f"   ⚠️ Resposta: {response.text[:100]}")
            except Exception as e:
                print(f"   ❌ Erro: {e}")
    
    return False

async def test_simples(token, cnpj="07526557011659"):
    """Testa consulta Simples Nacional"""
    print(f"\n🔍 Testando Simples Nacional com CNPJ: {cnpj}")
    
    urls = [
        f"https://gateway.apiserpro.serpro.gov.br/consulta-sn/v1/simples/{cnpj}",
        f"https://gateway.apiserpro.serpro.gov.br/consulta-sn-trial/v1/simples/{cnpj}",
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for url in urls:
            print(f"\n   Tentando: {url}")
            try:
                response = await client.get(
                    url,
                    headers={"Authorization": f"Bearer {token}"}
                )
                print(f"   Status: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"   ✅ SUCESSO! Resposta: {response.text[:200]}...")
                    return True
                elif response.status_code == 401:
                    print(f"   ❌ Não autorizado")
                elif response.status_code == 403:
                    print(f"   ❌ Proibido (precisa contratar)")
                elif response.status_code == 404:
                    print(f"   ⚠️ CNPJ não encontrado (mas API funcionou!)")
                    return True
                else:
                    print(f"   ⚠️ Resposta: {response.text[:100]}")
            except Exception as e:
                print(f"   ❌ Erro: {e}")
    
    return False

async def test_cpf(token, cpf="00000002569"):
    """Testa consulta CPF (que sabemos que funciona)"""
    print(f"\n🔍 Testando CPF (referência): {cpf}")
    
    url = f"https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v1/cpf/{cpf}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                url,
                headers={"Authorization": f"Bearer {token}"}
            )
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ✅ CPF funciona!")
                return True
            elif response.status_code == 404:
                print(f"   ⚠️ CPF não encontrado (mas API funcionou!)")
                return True
            else:
                print(f"   ❌ Resposta: {response.text[:100]}")
        except Exception as e:
            print(f"   ❌ Erro: {e}")
    
    return False

async def main():
    # 1. Obter token
    token = await get_token()
    
    if not token:
        print("\n❌ Não foi possível obter token. Verifique as credenciais.")
        return
    
    # 2. Testar CPF (referência - deve funcionar)
    cpf_ok = await test_cpf(token)
    
    # 3. Testar CAEPF
    caepf_ok = await test_caepf(token)
    
    # 4. Testar Simples Nacional
    simples_ok = await test_simples(token)
    
    # Resumo
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    print(f"   CPF (referência):      {'✅ Funciona' if cpf_ok else '❌ Não funciona'}")
    print(f"   CAEPF:                 {'✅ Funciona' if caepf_ok else '❌ Não contratado'}")
    print(f"   Simples Nacional:      {'✅ Funciona' if simples_ok else '❌ Não contratado'}")
    print("=" * 60)
    
    if caepf_ok or simples_ok:
        print("\n🎉 Boa notícia! Suas credenciais já têm acesso a alguns serviços!")
    else:
        print("\n⚠️ Suas credenciais só têm acesso ao CPF básico.")
        print("   Para CAEPF/Simples, pode ser necessário contratar adicional.")
        print("   MAS: Já implementei fallback para API CNPJá (gratuita)!")

if __name__ == "__main__":
    asyncio.run(main())
