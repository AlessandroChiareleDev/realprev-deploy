"""
Script para verificar se o certificado tem procuração para um CNPJ específico
Tenta fazer uma consulta simples no eSocial para validar acesso
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from esocial.esocial_client import ESocialClient
from config import ESOCIAL_AMBIENTE
from database import SessionLocal
from models import CertificadoEsocial

def verificar_procuracao(cnpj_empregador: str):
    """
    Verifica se o certificado configurado tem procuração para o CNPJ informado
    
    Args:
        cnpj_empregador: CNPJ a ser verificado (apenas números)
    """
    db = SessionLocal()
    
    try:
        # Buscar certificado ativo
        certificado = db.query(CertificadoEsocial).filter(
            CertificadoEsocial.ativo == True
        ).first()
        
        if not certificado:
            print("❌ Nenhum certificado ativo encontrado!")
            print("📋 Configure um certificado em: Configurações → Certificados")
            return False
        
        print(f"🔐 Certificado encontrado: {certificado.nome}")
        print(f"📅 Validade: {certificado.data_validade}")
        print(f"🌍 Ambiente: {ESOCIAL_AMBIENTE}")
        print(f"🏢 Testando CNPJ: {cnpj_empregador}")
        print("-" * 60)
        
        # Criar cliente eSocial
        client = ESocialClient(
            cert_path=certificado.caminho_arquivo,
            cert_password=certificado.senha
        )
        
        # Tentar consultar eventos (S-5001) - operação simples que valida procuração
        # Se o certificado não tiver procuração, o eSocial rejeita antes mesmo de processar
        
        # Criar XML de consulta simples S-5001
        from lxml import etree
        
        # Namespace
        ns = "http://www.esocial.gov.br/schema/consulta/identificadores-eventos/empregador/v1_0_0"
        
        # Criar envelope SOAP para consulta
        consulta_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" 
               xmlns:v1="http://www.esocial.gov.br/servicos/empregador/consulta/identificadores-eventos/v1_0_0">
    <soap:Body>
        <v1:ConsultarIdentificadoresEventosEmpregador>
            <v1:consulta>
                <ideEmpregador>
                    <tpInsc>1</tpInsc>
                    <nrInsc>{cnpj_empregador}</nrInsc>
                </ideEmpregador>
            </v1:consulta>
        </v1:ConsultarIdentificadoresEventosEmpregador>
    </soap:Body>
</soap:Envelope>"""
        
        print("📤 Enviando consulta de validação...")
        
        # URL de consulta (não precisa ser assinado)
        url_consulta = client.urls['consulta']
        
        # Headers
        headers = {
            'Content-Type': 'text/xml; charset=utf-8',
            'SOAPAction': 'http://www.esocial.gov.br/ConsultarIdentificadoresEventosEmpregador'
        }
        
        # Fazer requisição
        response = client.session.post(
            url_consulta,
            data=consulta_xml.encode('utf-8'),
            headers=headers,
            timeout=30
        )
        
        print(f"📥 Status HTTP: {response.status_code}")
        
        # Analisar resposta
        if response.status_code == 200:
            # Parse XML
            root = etree.fromstring(response.content)
            
            # Procurar por erros de autenticação/autorização
            # Se tiver erro de procuração, geralmente retorna código específico
            
            # Namespaces
            namespaces = {
                's': 'http://schemas.xmlsoap.org/soap/envelope/',
                'ns': 'http://www.esocial.gov.br/servicos/empregador/consulta/identificadores-eventos/retornoconsulta/v1_0_0'
            }
            
            # Buscar por erros
            fault = root.find('.//s:Fault', namespaces)
            if fault is not None:
                fault_string = fault.findtext('.//faultstring')
                print(f"❌ Erro na consulta: {fault_string}")
                
                if 'não autorizado' in fault_string.lower() or 'procuração' in fault_string.lower():
                    print("\n🚫 PROBLEMA CONFIRMADO: Certificado SEM procuração para este CNPJ!")
                    print("\n📋 Ações necessárias:")
                    print("   1. Acesse: https://login.esocial.gov.br")
                    print("   2. Faça login com o certificado do EMPREGADOR (CNPJ)")
                    print("   3. Vá em: Qualificação Cadastral → Procurações")
                    print(f"   4. Cadastre procuração para o CPF do certificado usado")
                    return False
                else:
                    print(f"⚠️  Outro erro encontrado (não relacionado a procuração)")
                    return None
            else:
                print("✅ SUCESSO: Certificado TEM procuração para este CNPJ!")
                print("\n🎯 O problema do erro 102 NÃO é falta de procuração.")
                print("   Pode ser evento S-2501 dependendo de eventos anteriores (S-1000, S-2500)")
                return True
        
        else:
            print(f"❌ Erro HTTP: {response.status_code}")
            print(f"Resposta: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ Erro ao verificar: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        cnpj = sys.argv[1].replace('.', '').replace('/', '').replace('-', '')
    else:
        # CNPJ padrão (do sistema)
        cnpj = "95591723000119"
    
    print("=" * 60)
    print("🔍 VERIFICAÇÃO DE PROCURAÇÃO ELETRÔNICA - eSocial")
    print("=" * 60)
    print()
    
    resultado = verificar_procuracao(cnpj)
    
    print()
    print("=" * 60)
    
    if resultado is True:
        print("✅ Certificado AUTORIZADO para este CNPJ")
        sys.exit(0)
    elif resultado is False:
        print("❌ Certificado NÃO AUTORIZADO para este CNPJ")
        sys.exit(1)
    else:
        print("⚠️  Não foi possível confirmar (verificar manualmente)")
        sys.exit(2)
