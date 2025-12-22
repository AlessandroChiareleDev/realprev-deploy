"""
Script de teste automatizado para validar endpoints principais
"""
import requests
import json

API_URL = "http://localhost:8001"

def test_login(username, password, expected_role):
    """Testa login e retorna token"""
    print(f"\n🔐 Testando login: {username}")
    data = {
        'username': username,
        'password': password
    }
    response = requests.post(f"{API_URL}/token", data=data)
    
    if response.status_code == 200:
        result = response.json()
        token = result['access_token']
        force_change = result.get('force_password_change', False)
        
        # Decodificar JWT para verificar role
        import base64
        payload = token.split('.')[1]
        # Adicionar padding se necessário
        payload += '=' * (4 - len(payload) % 4)
        decoded = json.loads(base64.b64decode(payload))
        actual_role = decoded.get('role')
        
        if actual_role == expected_role:
            print(f"  ✅ Login bem-sucedido | Role: {actual_role} | Force Change: {force_change}")
            return token
        else:
            print(f"  ❌ Role incorreta! Esperado: {expected_role}, Obtido: {actual_role}")
            return None
    else:
        print(f"  ❌ Login falhou: {response.status_code} - {response.text}")
        return None

def test_endpoint_with_rbac(endpoint, method, token, username, expected_status):
    """Testa endpoint com verificação de RBAC"""
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        if method == 'GET':
            response = requests.get(f"{API_URL}{endpoint}", headers=headers)
        elif method == 'POST':
            response = requests.post(f"{API_URL}{endpoint}", headers=headers, json={})
        elif method == 'DELETE':
            response = requests.delete(f"{API_URL}{endpoint}", headers=headers)
        else:
            print(f"  ⚠️  Método {method} não suportado")
            return
        
        status_ok = response.status_code == expected_status
        icon = "✅" if status_ok else "❌"
        print(f"  {icon} {method} {endpoint} | Status: {response.status_code} (esperado: {expected_status})")
        
        return status_ok
    except Exception as e:
        print(f"  ❌ Erro ao testar {endpoint}: {str(e)}")
        return False

def run_smoke_tests():
    """Executa bateria de smoke tests"""
    
    print("=" * 70)
    print("🧪 SMOKE TESTS - Sistema S2501")
    print("=" * 70)
    
    # Teste 1: Login de todos os perfis
    print("\n📋 Teste 1: Autenticação de Usuários")
    print("-" * 70)
    
    tokens = {}
    users = [
        ('admin_test', 'admin123', 'admin'),
        ('operador_test', 'operador123', 'operador'),
        ('consulta_test', 'consulta123', 'consulta'),
        ('user_test', 'user123', 'user')
    ]
    
    for username, password, expected_role in users:
        token = test_login(username, password, expected_role)
        if token:
            tokens[username] = token
    
    # Teste 2: Endpoints básicos (todos devem ter acesso)
    print("\n📋 Teste 2: Endpoints Públicos/Comuns")
    print("-" * 70)
    
    common_endpoints = [
        ('/tabcrprev/', 'GET', 200),
        ('/tipodepen/', 'GET', 200),
        ('/api/fae/', 'GET', 200),
    ]
    
    for endpoint, method, expected in common_endpoints:
        if 'admin_test' in tokens:
            test_endpoint_with_rbac(endpoint, method, tokens['admin_test'], 'admin_test', expected)
    
    # Teste 3: RBAC - Operações por perfil
    print("\n📋 Teste 3: Validação de RBAC")
    print("-" * 70)
    
    # Admin - pode tudo
    print("\n🔹 Perfil: ADMIN")
    if 'admin_test' in tokens:
        test_endpoint_with_rbac('/users/me/', 'GET', tokens['admin_test'], 'admin_test', 200)
        test_endpoint_with_rbac('/user-logs/', 'GET', tokens['admin_test'], 'admin_test', 200)
        test_endpoint_with_rbac('/repos-webservice/', 'GET', tokens['admin_test'], 'admin_test', 200)
    
    # Operador - sem acesso a admin endpoints
    print("\n🔹 Perfil: OPERADOR")
    if 'operador_test' in tokens:
        test_endpoint_with_rbac('/users/me/', 'GET', tokens['operador_test'], 'operador_test', 200)
        test_endpoint_with_rbac('/user-logs/', 'GET', tokens['operador_test'], 'operador_test', 403)
        test_endpoint_with_rbac('/repos-webservice/', 'GET', tokens['operador_test'], 'operador_test', 200)
    
    # Consulta - somente leitura
    print("\n🔹 Perfil: CONSULTA")
    if 'consulta_test' in tokens:
        test_endpoint_with_rbac('/users/me/', 'GET', tokens['consulta_test'], 'consulta_test', 200)
        test_endpoint_with_rbac('/repos-webservice/', 'GET', tokens['consulta_test'], 'consulta_test', 200)
    
    # User - acesso limitado
    print("\n🔹 Perfil: USER")
    if 'user_test' in tokens:
        test_endpoint_with_rbac('/users/me/', 'GET', tokens['user_test'], 'user_test', 200)
        test_endpoint_with_rbac('/user-logs/', 'GET', tokens['user_test'], 'user_test', 403)
    
    # Teste 4: Validação de dados
    print("\n📋 Teste 4: Integridade de Dados")
    print("-" * 70)
    
    if 'admin_test' in tokens:
        print("🔍 Verificando tabelas de referência...")
        
        # Verificar CNAE
        response = requests.get(f"{API_URL}/api/cnae/", headers={'Authorization': f"Bearer {tokens['admin_test']}"})
        if response.status_code == 200:
            cnae_count = len(response.json())
            print(f"  ✅ Tabela CNAE: {cnae_count} registros")
        else:
            print(f"  ❌ Erro ao carregar CNAE: {response.status_code}")
        
        # Verificar FPAS
        response = requests.get(f"{API_URL}/api/fpas/", headers={'Authorization': f"Bearer {tokens['admin_test']}"})
        if response.status_code == 200:
            fpas_count = len(response.json())
            print(f"  ✅ Tabela FPAS: {fpas_count} registros")
        else:
            print(f"  ❌ Erro ao carregar FPAS: {response.status_code}")
    
    print("\n" + "=" * 70)
    print("✅ Smoke Tests Concluídos!")
    print("=" * 70)
    print("\n💡 Próximos passos:")
    print("   1. Abra http://localhost:3000 no navegador")
    print("   2. Teste cada perfil manualmente usando o guia SMOKE_TESTS.md")
    print("   3. Valide CRUD, navegação entre abas, e funcionalidades específicas")
    print()

if __name__ == "__main__":
    try:
        run_smoke_tests()
    except Exception as e:
        print(f"\n❌ Erro crítico durante testes: {str(e)}")
        import traceback
        traceback.print_exc()
