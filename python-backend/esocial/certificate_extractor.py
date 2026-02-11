"""
Certificate Extractor - Extração de dados de certificados digitais A1
Extrai CPF/CNPJ, nome do titular, validade, emissor, etc.
"""
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.serialization import pkcs12
from datetime import datetime
import re
from typing import Dict, Optional

class CertificateExtractor:
    """Extrai informações de certificados digitais A1 (.pfx/.p12)"""
    
    @staticmethod
    def extract_cpf_cnpj_from_subject(subject_name: str) -> tuple[Optional[str], Optional[str], str]:
        """
        Extrai CPF ou CNPJ do Subject do certificado
        
        Returns:
            tuple: (cpf, cnpj, tipo) onde tipo = 'PF' ou 'PJ'
        """
        # Padrões comuns em certificados ICP-Brasil
        # CPF geralmente vem como: xxxxxxxx-xx ou CN=xxxxxxxxxxxxx:nome
        # CNPJ geralmente vem como: CN=nome:cnpj ou em OU
        
        cpf_pattern = r'(\d{11})|(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cnpj_pattern = r'(\d{14})|(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
        
        # Buscar CPF
        cpf_match = re.search(cpf_pattern, subject_name)
        if cpf_match:
            cpf = re.sub(r'\D', '', cpf_match.group(0))
            if len(cpf) == 11:
                return cpf, None, 'PF'
        
        # Buscar CNPJ
        cnpj_match = re.search(cnpj_pattern, subject_name)
        if cnpj_match:
            cnpj = re.sub(r'\D', '', cnpj_match.group(0))
            if len(cnpj) == 14:
                return None, cnpj, 'PJ'
        
        return None, None, 'PF'
    
    @staticmethod
    def extract_certificate_info(pfx_data: bytes, password: str) -> Dict:
        """
        Extrai informações completas do certificado A1
        
        Args:
            pfx_data: Conteúdo binário do arquivo .pfx
            password: Senha do certificado
            
        Returns:
            dict com informações do certificado
        """
        try:
            # Carregar certificado
            private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                pfx_data,
                password.encode('utf-8') if isinstance(password, str) else password,
                backend=default_backend()
            )
            
            if not certificate:
                raise ValueError("Certificado não encontrado no arquivo PFX")
            
            # Extrair subject (informações do titular)
            subject = certificate.subject
            subject_str = ', '.join([f"{attr.oid._name}={attr.value}" for attr in subject])
            
            # Nome comum (CN)
            cn_values = [attr.value for attr in subject if attr.oid._name == 'commonName']
            nome_titular = cn_values[0] if cn_values else 'Não identificado'
            
            # Extrair CPF/CNPJ
            cpf, cnpj, tipo_titular = CertificateExtractor.extract_cpf_cnpj_from_subject(subject_str)
            
            # Se não encontrou no subject, tentar no Subject Alternative Name
            if not cpf and not cnpj:
                try:
                    san_ext = certificate.extensions.get_extension_for_class(x509.SubjectAlternativeName)
                    for name in san_ext.value:
                        if isinstance(name, x509.RFC822Name):
                            email = name.value
                            # Tentar extrair do email
                            cpf_match = re.search(r'(\d{11})', email)
                            if cpf_match:
                                cpf = cpf_match.group(1)
                                tipo_titular = 'PF'
                                break
                except x509.ExtensionNotFound:
                    pass
            
            # Extrair emissor (CA)
            issuer = certificate.issuer
            issuer_cn = [attr.value for attr in issuer if attr.oid._name == 'commonName']
            emissor = issuer_cn[0] if issuer_cn else 'Não identificado'
            
            # Número de série
            numero_serie = format(certificate.serial_number, 'X')
            
            # Validade
            validade = certificate.not_valid_after
            
            # Verificar se está vencido
            esta_valido = datetime.now() < validade
            
            return {
                'sucesso': True,
                'nome_titular': nome_titular,
                'cpf_titular': cpf,
                'cnpj': cnpj,
                'tipo_titular': tipo_titular,
                'numero_serie': numero_serie,
                'emissor': emissor,
                'validade': validade,
                'esta_valido': esta_valido,
                'dias_restantes': (validade - datetime.now()).days if esta_valido else 0,
                'subject_completo': subject_str
            }
            
        except ValueError as e:
            return {
                'sucesso': False,
                'erro': f"Senha incorreta ou arquivo inválido: {str(e)}"
            }
        except Exception as e:
            return {
                'sucesso': False,
                'erro': f"Erro ao processar certificado: {str(e)}"
            }
    
    @staticmethod
    def extract_from_file(pfx_path: str, password: str) -> Dict:
        """
        Extrai informações de um arquivo .pfx no disco
        
        Args:
            pfx_path: Caminho do arquivo .pfx
            password: Senha do certificado
            
        Returns:
            dict com informações do certificado
        """
        try:
            with open(pfx_path, 'rb') as f:
                pfx_data = f.read()
            
            return CertificateExtractor.extract_certificate_info(pfx_data, password)
            
        except FileNotFoundError:
            return {
                'sucesso': False,
                'erro': f"Arquivo não encontrado: {pfx_path}"
            }
        except Exception as e:
            return {
                'sucesso': False,
                'erro': f"Erro ao ler arquivo: {str(e)}"
            }


# Teste standalone
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Uso: python certificate_extractor.py <arquivo.pfx> <senha>")
        sys.exit(1)
    
    pfx_path = sys.argv[1]
    senha = sys.argv[2]
    
    print("🔍 Extraindo informações do certificado...")
    print("-" * 60)
    
    info = CertificateExtractor.extract_from_file(pfx_path, senha)
    
    if info['sucesso']:
        print(f"✅ Certificado extraído com sucesso!")
        print()
        print(f"👤 Nome: {info['nome_titular']}")
        print(f"🆔 Tipo: {info['tipo_titular']}")
        
        if info['cpf_titular']:
            cpf = info['cpf_titular']
            print(f"📄 CPF: {cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}")
        
        if info['cnpj']:
            cnpj = info['cnpj']
            print(f"🏢 CNPJ: {cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}")
        
        print(f"📅 Validade: {info['validade'].strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"⏰ Dias restantes: {info['dias_restantes']}")
        print(f"✅ Válido: {'Sim' if info['esta_valido'] else 'Não'}")
        print(f"🔐 Emissor: {info['emissor']}")
        print(f"#️⃣  Nº Série: {info['numero_serie']}")
        print()
        print(f"📋 Subject: {info['subject_completo']}")
    else:
        print(f"❌ Erro: {info['erro']}")
