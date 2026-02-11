"""
Serviço de Listagem de Procurações via API eSocial
Versão independente para não interferir com ProcuracaoService existente
Data: 01/02/2026
"""
import requests
import logging
from typing import List, Dict
import tempfile
import os
from lxml import etree
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.backends import default_backend
from datetime import datetime
from sqlalchemy.orm import Session
import models

logger = logging.getLogger(__name__)

class ProcuracaoListaService:
    """Consulta lista de procurações via API SOAP do eSocial"""
    
    # URLs da API de consulta de procurações
    URLS = {
        'producao': 'https://webservices.producao.esocial.gov.br/servicos/empregador/consultarProcuracao/WsConsultarProcuracao.svc',
        'producao-restrita': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarProcuracao/WsConsultarProcuracao.svc'
    }
    
    @staticmethod
    def _convert_pfx_to_pem(pfx_path: str, password: str):
        """Converte certificado PFX para PEM (temporário)"""
        with open(pfx_path, 'rb') as f:
            pfx_data = f.read()
        
        private_key, certificate, ca_certs = pkcs12.load_key_and_certificates(
            pfx_data,
            password.encode('utf-8'),
            backend=default_backend()
        )
        
        # Criar arquivos temporários
        cert_pem = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
        key_pem = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
        
        # Escrever certificado
        cert_pem.write(certificate.public_bytes(serialization.Encoding.PEM))
        cert_pem.close()
        
        # Escrever chave privada
        key_pem.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
        key_pem.close()
        
        return cert_pem.name, key_pem.name
    
    @staticmethod
    def _build_soap_envelope(cpf_titular: str) -> str:
        """Monta envelope SOAP para consulta de procurações"""
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope 
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:esoc="http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0">
    <soapenv:Header/>
    <soapenv:Body>
        <esoc:ConsultarProcuracao>
            <esoc:cpfProcurador>{cpf_titular}</esoc:cpfProcurador>
        </esoc:ConsultarProcuracao>
    </soapenv:Body>
</soapenv:Envelope>"""
    
    @staticmethod
    def _parse_resposta_xml(xml_response: str) -> List[Dict]:
        """
        Faz parse da resposta XML do eSocial
        
        Retorna lista de procurações:
        [
            {
                'cnpj_cpf': '12345678000190',
                'tipo': 'PJ',
                'nome': 'EMPRESA XYZ LTDA',
                'numero_procuracao': 'BR202600001',
                'data_inicio': '2026-01-01',
                'data_fim': '2026-12-31',
                'eventos_autorizados': ['S-1000', 'S-2500']
            }
        ]
        """
        try:
            # Parse XML
            root = etree.fromstring(xml_response.encode('utf-8'))
            
            # Namespaces
            namespaces = {
                'soap': 'http://schemas.xmlsoap.org/soap/envelope/',
                'esoc': 'http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0'
            }
            
            procuracoes = []
            
            # Buscar elementos de procuração
            for proc_element in root.xpath('//esoc:procuracao', namespaces=namespaces):
                try:
                    cnpj_cpf = proc_element.xpath('esoc:cnpjCpfOutorgante/text()', namespaces=namespaces)
                    nome = proc_element.xpath('esoc:nomeOutorgante/text()', namespaces=namespaces)
                    numero = proc_element.xpath('esoc:numeroProcuracao/text()', namespaces=namespaces)
                    dt_inicio = proc_element.xpath('esoc:dataInicio/text()', namespaces=namespaces)
                    dt_fim = proc_element.xpath('esoc:dataFim/text()', namespaces=namespaces)
                    eventos = proc_element.xpath('esoc:tiposEventos/esoc:evento/text()', namespaces=namespaces)
                    
                    if cnpj_cpf:
                        cnpj_cpf_str = cnpj_cpf[0]
                        procuracoes.append({
                            'cnpj_cpf': cnpj_cpf_str,
                            'tipo': 'PJ' if len(cnpj_cpf_str) == 14 else 'PF',
                            'nome': nome[0] if nome else 'Não informado',
                            'numero_procuracao': numero[0] if numero else None,
                            'data_inicio': dt_inicio[0] if dt_inicio else None,
                            'data_fim': dt_fim[0] if dt_fim else None,
                            'eventos_autorizados': eventos if eventos else []
                        })
                except Exception as e:
                    logger.warning(f"Erro ao processar procuração individual: {e}")
                    continue
            
            return procuracoes
            
        except Exception as e:
            logger.error(f"Erro ao fazer parse do XML: {e}", exc_info=True)
            return []
    
    @staticmethod
    def consultar_procuracoes_api(
        cert_path: str,
        cert_password: str,
        cpf_titular: str,
        ambiente: str = 'producao-restrita'
    ) -> Dict:
        """
        Consulta procurações na API oficial do eSocial
        
        Args:
            cert_path: Caminho do certificado .pfx
            cert_password: Senha do certificado
            cpf_titular: CPF do procurador (titular do certificado)
            ambiente: 'producao' ou 'producao-restrita'
        
        Returns:
            {
                'sucesso': bool,
                'procuracoes': [...]
            }
        """
        cert_pem_path = None
        key_pem_path = None
        
        try:
            logger.info("=== INÍCIO CONSULTA API PROCURAÇÕES ===")
            logger.info(f"CPF Procurador: {cpf_titular}")
            logger.info(f"Ambiente: {ambiente}")
            
            # Converter certificado para PEM
            cert_pem_path, key_pem_path = ProcuracaoListaService._convert_pfx_to_pem(
                cert_path, cert_password
            )
            
            # Montar envelope SOAP
            soap_envelope = ProcuracaoListaService._build_soap_envelope(cpf_titular)
            
            # URL da API
            url = ProcuracaoListaService.URLS.get(ambiente)
            if not url:
                return {
                    'sucesso': False,
                    'erro': f'Ambiente inválido: {ambiente}'
                }
            
            logger.info(f"URL: {url}")
            
            # Fazer requisição SOAP
            response = requests.post(
                url,
                data=soap_envelope,
                cert=(cert_pem_path, key_pem_path),
                headers={
                    'Content-Type': 'text/xml; charset=utf-8',
                    'SOAPAction': 'http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0/ServicoConsultarProcuracao/ConsultarProcuracao'
                },
                verify=True,
                timeout=30
            )
            
            logger.info(f"Status HTTP: {response.status_code}")
            logger.info(f"Headers resposta: {response.headers}")
            logger.info(f"Primeiros 1000 caracteres da resposta: {response.text[:1000]}")
            
            if response.status_code == 200:
                # Parse resposta
                procuracoes = ProcuracaoListaService._parse_resposta_xml(response.text)
                
                logger.info(f"✅ {len(procuracoes)} procurações encontradas")
                logger.info("=== FIM CONSULTA API ===")
                
                return {
                    'sucesso': True,
                    'procuracoes': procuracoes,
                    'total': len(procuracoes)
                }
            else:
                logger.error(f"Erro HTTP {response.status_code}")
                logger.error(f"Resposta: {response.text[:500]}")
                
                return {
                    'sucesso': False,
                    'erro': f'Erro HTTP {response.status_code}',
                    'detalhes': response.text[:500]
                }
                
        except requests.exceptions.SSLError as e:
            logger.error(f"Erro SSL: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': f'Erro SSL: {str(e)}'
            }
        except Exception as e:
            logger.error(f"Erro na consulta: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': str(e)
            }
        finally:
            # Limpar arquivos temporários
            if cert_pem_path and os.path.exists(cert_pem_path):
                os.unlink(cert_pem_path)
            if key_pem_path and os.path.exists(key_pem_path):
                os.unlink(key_pem_path)
    
    @staticmethod
    def sincronizar_procuracoes_banco(
        certificado_id: int,
        cert_path: str,
        cert_password: str,
        ambiente: str,
        db_session: Session
    ) -> Dict:
        """
        Consulta procurações na API e salva no banco de dados
        
        Returns:
            {
                'sucesso': bool,
                'total_procuracoes': int,
                'novas': int,
                'atualizadas': int
            }
        """
        try:
            # Buscar certificado
            certificado = db_session.query(models.Certificado).filter(
                models.Certificado.id == certificado_id
            ).first()
            
            if not certificado or not certificado.cpf_titular:
                return {
                    'sucesso': False,
                    'erro': 'Certificado inválido ou sem CPF'
                }
            
            # Consultar API
            resultado = ProcuracaoListaService.consultar_procuracoes_api(
                cert_path=cert_path,
                cert_password=cert_password,
                cpf_titular=certificado.cpf_titular,
                ambiente=ambiente
            )
            
            if not resultado['sucesso']:
                return resultado
            
            procuracoes = resultado['procuracoes']
            
            novas = 0
            atualizadas = 0
            
            # Salvar no banco
            for proc in procuracoes:
                existing = db_session.query(models.ProcuracaoEletronica).filter(
                    models.ProcuracaoEletronica.certificado_id == certificado_id,
                    models.ProcuracaoEletronica.cnpj_cpf_outorgante == proc['cnpj_cpf']
                ).first()
                
                if existing:
                    # Atualizar
                    existing.nome_outorgante = proc['nome']
                    existing.numero_procuracao = proc.get('numero_procuracao')
                    existing.data_inicio = proc.get('data_inicio')
                    existing.data_fim = proc.get('data_fim')
                    existing.tipos_eventos_autorizados = ','.join(proc.get('eventos_autorizados', []))
                    existing.status = 'ativa'
                    existing.validada_em = datetime.now()
                    atualizadas += 1
                else:
                    # Criar nova
                    nova = models.ProcuracaoEletronica(
                        certificado_id=certificado_id,
                        cnpj_cpf_outorgante=proc['cnpj_cpf'],
                        nome_outorgante=proc['nome'],
                        tipo_outorgante=proc['tipo'],
                        numero_procuracao=proc.get('numero_procuracao'),
                        data_inicio=proc.get('data_inicio'),
                        data_fim=proc.get('data_fim'),
                        tipos_eventos_autorizados=','.join(proc.get('eventos_autorizados', [])),
                        status='ativa',
                        validada_em=datetime.now()
                    )
                    db_session.add(nova)
                    novas += 1
            
            db_session.commit()
            
            return {
                'sucesso': True,
                'total_procuracoes': len(procuracoes),
                'novas': novas,
                'atualizadas': atualizadas,
                'mensagem': f'{novas} novas procurações, {atualizadas} atualizadas'
            }
            
        except Exception as e:
            db_session.rollback()
            logger.error(f"Erro ao sincronizar com banco: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': str(e)
            }
