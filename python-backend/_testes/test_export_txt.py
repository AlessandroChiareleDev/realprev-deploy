"""
Teste do endpoint de exportação de logs de cálculo em TXT
Demonstra como usar o endpoint /calculate-preview-export/{cpf}
"""
import requests
import json
from datetime import datetime

# Configurações
BASE_URL = "http://localhost:8000"
CPF_TESTE = "12345678901"

# Dados de login (ajustar conforme necessário)
LOGIN_DATA = {
    "username": "admin",
    "password": "admin123"
}

def test_export_calculation_logs():
    """
    Testa o endpoint de exportação de logs de cálculo
    """
    
    # 1. Fazer login para obter token
    print("🔑 Fazendo login...")
    login_response = requests.post(f"{BASE_URL}/login", data=LOGIN_DATA)
    
    if login_response.status_code != 200:
        print(f"❌ Erro no login: {login_response.status_code}")
        print(login_response.text)
        return
    
    token = login_response.json().get("access_token")
    print(f"✅ Login realizado com sucesso")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 2. Preparar dados de cálculo (exemplo simplificado)
    calculation_data = {
        "form_data": {
            "ideEmpregador": {
                "tpInsc": "1",
                "nrInsc": "12345678000195",
                "codCNAE": "6201500",  # Ou "9700500" para testar DOMÉSTICO
                "natJur": "2062",
                "optante_mei": False,
                "optante_simples": False
            },
            "infoProcesso": {
                "origem": "1",
                "nrProcTrab": "0001234-56.2023.5.01.0001",
                "obsProcTrab": "Processo de teste",
                "dtSent": "2023-12-01",
                "ufVara": "SP",
                "codVara": "00001",
                "codMunic": "3550308"
            },
            "ideTrabalhador": {
                "cpfTrab": CPF_TESTE,
                "nmTrab": "Trabalhador Teste",
                "dtNascto": "1990-01-01",
                "depIRRF": 0
            },
            "infoContr": [{
                "tpContr": 1,
                "indContr": "S",
                "dtAdm": "2020-01-01",
                "dtTerm": "2023-12-31",
                "matricula": "001",
                "codCateg": "101",
                "natAtividade": 1,
                "tpRegTrab": 1,
                "tpRegPrev": 1,
                "dtBase": 1
            }],
            "calcTrib": [{
                "perRef": "2023-01",
                "vrBcCp00": "5000.00",
                "vrBcCp13": "0.00",
                "vrBcCpMensal": "5000.00",
                "vrDescCP": "550.00",
                "vrCpSeg": "550.00"
            }]
        },
        "calc_params": {
            "has_installment": False,
            "installment_type": None,
            "num_installments": 0,
            "per_apur_pgto": None
        }
    }
    
    # 3. Chamar endpoint de exportação
    print(f"\n📊 Solicitando exportação de logs para CPF {CPF_TESTE}...")
    export_response = requests.post(
        f"{BASE_URL}/calculate-preview-export/{CPF_TESTE}",
        headers=headers,
        json=calculation_data
    )
    
    if export_response.status_code != 200:
        print(f"❌ Erro na exportação: {export_response.status_code}")
        print(export_response.text)
        return
    
    # 4. Salvar arquivo TXT
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"calculo_logs_{CPF_TESTE}_{timestamp}.txt"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(export_response.text)
    
    print(f"✅ Arquivo exportado com sucesso: {filename}")
    print(f"📄 Tamanho: {len(export_response.text)} caracteres")
    
    # 5. Mostrar prévia do conteúdo
    print("\n" + "="*80)
    print("PRÉVIA DO ARQUIVO EXPORTADO:")
    print("="*80)
    lines = export_response.text.split('\n')
    for line in lines[:50]:  # Primeiras 50 linhas
        print(line)
    
    if len(lines) > 50:
        print("\n... (conteúdo truncado) ...")
        print(f"\nTotal de linhas: {len(lines)}")
    
    print("\n" + "="*80)
    print(f"✅ TESTE CONCLUÍDO - Arquivo salvo em: {filename}")
    print("="*80)


def test_export_with_installments():
    """
    Testa exportação com parcelamento
    """
    print("\n\n" + "="*80)
    print("TESTE COM PARCELAMENTO")
    print("="*80)
    
    # Login
    login_response = requests.post(f"{BASE_URL}/login", data=LOGIN_DATA)
    token = login_response.json().get("access_token")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Dados com parcelamento judicial
    calculation_data = {
        "form_data": {
            "ideEmpregador": {
                "tpInsc": "1",
                "nrInsc": "12345678000195",
                "codCNAE": "6201500",
                "natJur": "2062",
                "optante_mei": False,
                "optante_simples": False
            },
            "infoProcesso": {
                "origem": "1",
                "nrProcTrab": "0001234-56.2023.5.01.0001",
                "obsProcTrab": "Processo com parcelamento",
                "dtSent": "2023-12-01",
                "ufVara": "SP",
                "codVara": "00001",
                "codMunic": "3550308"
            },
            "ideTrabalhador": {
                "cpfTrab": CPF_TESTE,
                "nmTrab": "Trabalhador Teste Parcelado",
                "dtNascto": "1990-01-01",
                "depIRRF": 0
            },
            "infoContr": [{
                "tpContr": 1,
                "indContr": "S",
                "dtAdm": "2020-01-01",
                "dtTerm": "2023-12-31",
                "matricula": "001",
                "codCateg": "101",
                "natAtividade": 1,
                "tpRegTrab": 1,
                "tpRegPrev": 1,
                "dtBase": 1
            }],
            "calcTrib": [{
                "perRef": "2023-01",
                "vrBcCp00": "5000.00",
                "vrBcCp13": "0.00",
                "vrBcCpMensal": "5000.00",
                "vrDescCP": "550.00",
                "vrCpSeg": "550.00"
            }]
        },
        "calc_params": {
            "has_installment": True,
            "installment_type": "judicial",
            "num_installments": 6,
            "per_apur_pgto": "01/2024"
        }
    }
    
    print(f"📊 Exportando cálculo COM PARCELAMENTO (6x judicial)...")
    export_response = requests.post(
        f"{BASE_URL}/calculate-preview-export/{CPF_TESTE}",
        headers=headers,
        json=calculation_data
    )
    
    if export_response.status_code == 200:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"calculo_logs_parcelado_{CPF_TESTE}_{timestamp}.txt"
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(export_response.text)
        
        print(f"✅ Arquivo parcelado exportado: {filename}")
        print(f"📄 Tamanho: {len(export_response.text)} caracteres")
    else:
        print(f"❌ Erro: {export_response.status_code}")
        print(export_response.text)


def test_export_domestico():
    """
    Testa exportação com CNAE DOMÉSTICO (9700500)
    """
    print("\n\n" + "="*80)
    print("TESTE COM CNAE DOMÉSTICO (9700500)")
    print("="*80)
    
    # Login
    login_response = requests.post(f"{BASE_URL}/login", data=LOGIN_DATA)
    token = login_response.json().get("access_token")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Dados com CNAE DOMÉSTICO
    calculation_data = {
        "form_data": {
            "ideEmpregador": {
                "tpInsc": "2",  # CPF para doméstico
                "nrInsc": "12345678901",
                "codCNAE": "9700500",  # CNAE DOMÉSTICO
                "natJur": "4090",  # Pessoa Física
                "optante_mei": False,
                "optante_simples": False
            },
            "infoProcesso": {
                "origem": "1",
                "nrProcTrab": "0001234-56.2023.5.01.0001",
                "obsProcTrab": "Processo doméstico",
                "dtSent": "2023-12-01",
                "ufVara": "SP",
                "codVara": "00001",
                "codMunic": "3550308"
            },
            "ideTrabalhador": {
                "cpfTrab": CPF_TESTE,
                "nmTrab": "Empregado Doméstico Teste",
                "dtNascto": "1990-01-01",
                "depIRRF": 0
            },
            "infoContr": [{
                "tpContr": 1,
                "indContr": "S",
                "dtAdm": "2020-01-01",
                "dtTerm": "2023-12-31",
                "matricula": "001",
                "codCateg": "102",  # Empregado Doméstico
                "natAtividade": 1,
                "tpRegTrab": 1,
                "tpRegPrev": 1,
                "dtBase": 1
            }],
            "calcTrib": [{
                "perRef": "2023-01",
                "vrBcCp00": "2000.00",
                "vrBcCp13": "0.00",
                "vrBcCpMensal": "2000.00",
                "vrDescCP": "220.00",
                "vrCpSeg": "220.00"
            }]
        },
        "calc_params": {
            "has_installment": False,
            "installment_type": None,
            "num_installments": 0,
            "per_apur_pgto": None
        }
    }
    
    print(f"📊 Exportando cálculo DOMÉSTICO...")
    export_response = requests.post(
        f"{BASE_URL}/calculate-preview-export/{CPF_TESTE}",
        headers=headers,
        json=calculation_data
    )
    
    if export_response.status_code == 200:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"calculo_logs_domestico_{CPF_TESTE}_{timestamp}.txt"
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(export_response.text)
        
        print(f"✅ Arquivo DOMÉSTICO exportado: {filename}")
        print(f"📄 Tamanho: {len(export_response.text)} caracteres")
        
        # Verificar se há menção à regra DOMÉSTICO nos logs
        if "DOMÉSTICO" in export_response.text:
            print("✅ Regra DOMÉSTICO detectada nos logs!")
        else:
            print("⚠️ Regra DOMÉSTICO não detectada nos logs")
    else:
        print(f"❌ Erro: {export_response.status_code}")
        print(export_response.text)


if __name__ == "__main__":
    print("="*80)
    print("TESTES DE EXPORTAÇÃO DE LOGS DE CÁLCULO")
    print("="*80)
    print("\n⚠️ ATENÇÃO: Certifique-se de que o backend está rodando em http://localhost:8000")
    print("⚠️ Ajuste as credenciais de login se necessário\n")
    
    input("Pressione ENTER para continuar...")
    
    # Executar testes
    test_export_calculation_logs()
    test_export_with_installments()
    test_export_domestico()
    
    print("\n\n" + "="*80)
    print("TODOS OS TESTES CONCLUÍDOS!")
    print("="*80)
    print("\n📁 Verifique os arquivos .txt gerados no diretório atual")
