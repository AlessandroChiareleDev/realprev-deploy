"""
Assinatura Digital de XML com padrão XMLDSig
Utilizado para assinar XMLs do eSocial
Implementação compatível com padrão eSocial
"""

from lxml import etree
import signxml
from signxml import XMLSigner, XMLVerifier
from cryptography.hazmat.primitives.serialization import pkcs12, Encoding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
import base64
import os


class XMLSignatureManager:
    """Gerencia assinatura digital de XMLs"""
    
    @staticmethod
    def sign_xml(xml_path: str, cert_path: str, cert_password: str) -> str:
        """
        Assina XML com certificado digital
        
        Args:
            xml_path: Caminho do arquivo XML a ser assinado
            cert_path: Caminho do certificado .pfx
            cert_password: Senha do certificado
            
        Returns:
            Caminho do arquivo XML assinado
            
        Raises:
            FileNotFoundError: Se XML ou certificado não existir
            ValueError: Se senha incorreta ou erro na assinatura
        """
        try:
            # Verificar se arquivos existem
            if not os.path.exists(xml_path):
                raise FileNotFoundError(f"Arquivo XML não encontrado: {xml_path}")
            
            if not os.path.exists(cert_path):
                raise FileNotFoundError(f"Certificado não encontrado: {cert_path}")
            
            # Carregar certificado
            with open(cert_path, 'rb') as f:
                pfx_data = f.read()
            
            try:
                private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                    pfx_data,
                    cert_password.encode(),
                    backend=default_backend()
                )
            except Exception as e:
                if "password" in str(e).lower() or "decrypt" in str(e).lower():
                    raise ValueError("Senha do certificado incorreta")
                raise ValueError(f"Erro ao carregar certificado: {str(e)}")
            
            # Carregar XML (já validado no endpoint)
            with open(xml_path, 'rb') as f:
                xml_data = f.read()
            
            # Parse XML
            try:
                root = etree.fromstring(xml_data)
            except etree.XMLSyntaxError as e:
                raise ValueError(f"XML inválido (linha {e.lineno}, col {e.offset}): {str(e)}")
            
            # Encontrar elemento a ser assinado
            evento_element = None
            
            # 1. Tentar namespace genérico (novo formato)
            evento_element = root.find('./{http://www.esocial.gov.br}evtProcTrab')
            if evento_element is None:
                evento_element = root.find('./{http://www.esocial.gov.br}evtInfoComplPer')
            
            # 2. Tentar namespaces versionados (formato antigo)
            if evento_element is None:
                namespaces_to_try = [
                    'v_S_01_02_00',  # S-1.2 (atual)
                    'v_S_01_03_00',  # S-1.3
                    'v_S_01_01_00'   # S-1.1
                ]
                
                for ns_version in namespaces_to_try:
                    if evento_element is None:
                        evento_element = root.find(f'.//{{http://www.esocial.gov.br/schema/evt/evtProcTrab/{ns_version}}}evtProcTrab')
                    if evento_element is None:
                        evento_element = root.find(f'.//{{http://www.esocial.gov.br/schema/evt/evtInfoComplPer/{ns_version}}}evtInfoComplPer')
            
            # 3. Fallback: buscar qualquer elemento com 'evt' no nome
            if evento_element is None:
                for child in root:
                    if 'evt' in child.tag.lower():
                        evento_element = child
                        break
            
            if evento_element is None:
                raise ValueError("Elemento do evento não encontrado no XML")
            
            # Obter ID (eSocial usa 'Id' com I maiúsculo)
            evento_id = evento_element.get('Id') or evento_element.get('id')
            
            # Garantir que o atributo seja 'Id' (maiúsculo) conforme padrão eSocial
            if not evento_id:
                evento_id = 'ID1'
            
            # Remover atributo 'id' minúsculo se existir e adicionar 'Id' maiúsculo
            if evento_element.get('id'):
                del evento_element.attrib['id']
            evento_element.set('Id', evento_id)
            
            # USAR signxml que funciona corretamente
            from signxml import XMLSigner
            signer = XMLSigner(
                method=signxml.methods.enveloped,
                signature_algorithm="rsa-sha256",
                digest_algorithm="sha256",
                c14n_algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"
            )
            
            # Converter certificado para PEM
            cert_pem = certificate.public_bytes(Encoding.PEM)
            
            # S-2500 exige URI vazio (assinatura sobre todo o documento)
            # S-2501 usa referência ao ID do evento
            is_s2500 = 'evtProcTrab' in evento_element.tag
            
            if is_s2500:
                # Para S-2500: assinar todo o documento (sem reference_uri)
                # Signature fica como IRMÃO de evtProcTrab dentro de eSocial (conforme XSD linha 974)
                signed_root = signer.sign(
                    root,
                    key=private_key,
                    cert=cert_pem
                )
            else:
                # Para S-2501: assinar com referência ao ID
                signed_root = signer.sign(
                    root,
                    key=private_key,
                    cert=cert_pem,
                    reference_uri='#' + evento_id
                )
            
            # Gerar nome do arquivo assinado
            base_name = os.path.basename(xml_path)
            file_name_without_ext = os.path.splitext(base_name)[0]
            signed_filename = f"{file_name_without_ext}_ASSINADO.xml"
            signed_path = os.path.join(os.path.dirname(xml_path), signed_filename)
            
            # Salvar XML assinado
            with open(signed_path, 'wb') as f:
                f.write(etree.tostring(signed_root, 
                                      pretty_print=True, 
                                      xml_declaration=True, 
                                      encoding='UTF-8'))
            
            return signed_path
            
        except Exception as e:
            raise ValueError(f"Erro ao assinar XML: {str(e)}")
    
    @staticmethod
    def verify_signature(xml_path: str, cert_path: str = None) -> bool:
        """
        Verifica assinatura digital de um XML
        
        Args:
            xml_path: Caminho do arquivo XML assinado
            cert_path: Caminho do certificado (opcional)
            
        Returns:
            True se assinatura válida, False caso contrário
        """
        try:
            # Carregar XML
            with open(xml_path, 'rb') as f:
                xml_data = f.read()
            
            # Parse XML
            root = etree.fromstring(xml_data)
            
            # Verificar assinatura
            verifier = XMLVerifier()
            
            if cert_path:
                # Carregar certificado para verificação
                with open(cert_path, 'rb') as f:
                    cert_data = f.read()
                verified_data = verifier.verify(root, x509_cert=cert_data)
            else:
                # Verificar com certificado embutido na assinatura
                verified_data = verifier.verify(root)
            
            return True
            
        except Exception as e:
            print(f"Erro ao verificar assinatura: {e}")
            return False
    
    @staticmethod
    def get_signature_info(xml_path: str) -> dict:
        """
        Extrai informações da assinatura digital
        
        Args:
            xml_path: Caminho do arquivo XML assinado
            
        Returns:
            Dicionário com informações da assinatura
        """
        try:
            # Carregar XML
            with open(xml_path, 'rb') as f:
                xml_data = f.read()
            
            root = etree.fromstring(xml_data)
            
            # Buscar elemento Signature
            ns = {'ds': 'http://www.w3.org/2000/09/xmldsig#'}
            signature = root.find('.//ds:Signature', namespaces=ns)
            
            if signature is None:
                return {"assinado": False}
            
            # Extrair informações
            signature_value = signature.find('.//ds:SignatureValue', namespaces=ns)
            x509_certificate = signature.find('.//ds:X509Certificate', namespaces=ns)
            
            return {
                "assinado": True,
                "algoritmo": "RSA-SHA256",
                "tem_certificado": x509_certificate is not None,
                "signature_length": len(signature_value.text) if signature_value is not None else 0
            }
            
        except Exception as e:
            return {"assinado": False, "erro": str(e)}
