"""
Serviço para consultar procurações eletrônicas no eSocial
Data: 01/02/2026
"""
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, date
from typing import List, Dict, Optional
import logging
from pathlib import Path
import tempfile
import os
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.backends import default_backend

logger = logging.getLogger(__name__)

class ProcuracaoService:
    """Serviço para consultar e gerenciar procurações eletrônicas do eSocial"""
    
    # URLs dos ambientes eSocial
    URLS = {
        'producao': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarProcuracao/WsConsultarProcuracao.svc',
        'producao-restrita': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarProcuracao/WsConsultarProcuracao.svc'
    }
    
    @staticmethod
    def _convert_pfx_to_pem(pfx_path: str, password: str) -> tuple:
        """
        Converte arquivo .pfx para certificado e chave em formato PEM
        
        Returns:
            (cert_pem_path, key_pem_path): Caminhos dos arquivos temporários
        """
        try:
            # Ler arquivo .pfx
            with open(pfx_path, 'rb') as f:
                pfx_data = f.read()
            
            # Extrair certificado e chave privada
            private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                pfx_data,
                password.encode(),
                backend=default_backend()
            )
            
            # Criar arquivos temporários
            cert_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.pem', delete=False)
            key_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.pem', delete=False)
            
            # Escrever certificado
            cert_pem = certificate.public_bytes(serialization.Encoding.PEM)
            cert_file.write(cert_pem)
            cert_file.close()
            
            # Escrever chave privada
            key_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            )
            key_file.write(key_pem)
            key_file.close()
            
            return (cert_file.name, key_file.name)
            
        except Exception as e:
            logger.error(f"Erro ao converter .pfx para PEM: {e}", exc_info=True)
            raise

    @staticmethod
    def consultar_procuracoes_esocial(
        cpf_titular: str,
        cert_path: str,
        cert_password: str,
        ambiente: str = 'producao-restrita'
    ) -> Dict:
        """
        Consulta procurações eletrônicas do eSocial
        
        Args:
            cpf_titular: CPF do titular do certificado (outorgado)
            cert_path: Caminho do certificado .pfx
            cert_password: Senha do certificado
            ambiente: 'producao' ou 'producao-restrita'
            
        Returns:
            {
                'sucesso': bool,
                'procuracoes': [
                    {
                        'cnpj_cpf_outorgante': str,
                        'nome_outorgante': str,
                        'tipo_outorgante': str,
                        'numero_procuracao': str,
                        'data_inicio': date,
                        'data_fim': date,
                        'tipos_eventos_autorizados': List[str],
                        'status': str
                    }
                ],
                'erro': str (se houver)
            }
        """
        
        cert_pem_path = None
        key_pem_path = None
        
        try:
            # Converter .pfx para PEM
            logger.info(f"Convertendo certificado .pfx para PEM...")
            cert_pem_path, key_pem_path = ProcuracaoService._convert_pfx_to_pem(cert_path, cert_password)
            logger.info(f"Certificado convertido: {cert_pem_path}, {key_pem_path}")
            
            # Montar XML SOAP de consulta
            soap_envelope = ProcuracaoService._build_consulta_soap(cpf_titular)
            
            # URL do webservice
            url = ProcuracaoService.URLS.get(ambiente)
            
            if not url:
                return {
                    'sucesso': False,
                    'erro': f'Ambiente inválido: {ambiente}'
                }
            
            # Headers SOAP
            headers = {
                'Content-Type': 'text/xml; charset=utf-8',
                'SOAPAction': 'http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0/ServicoConsultarProcuracao/ConsultarProcuracao'
            }
            
            logger.info(f"Consultando eSocial em: {url}")
            
            # Fazer requisição ao eSocial com certificado
            response = requests.post(
                url,
                data=soap_envelope,
                headers=headers,
                cert=(cert_pem_path, key_pem_path),
                timeout=30,
                verify=True
            )
            
            logger.info(f"Resposta eSocial: Status {response.status_code}")
            
            if response.status_code != 200:
                return {
                    'sucesso': False,
                    'erro': f'Erro HTTP {response.status_code}: {response.text}'
                }
            
            # Parse da resposta
            procuracoes = ProcuracaoService._parse_resposta_procuracoes(response.text)
            
            return {
                'sucesso': True,
                'procuracoes': procuracoes
            }
            
        except requests.exceptions.SSLError as e:
            logger.error(f"Erro SSL: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': f'Erro SSL ao conectar com eSocial: {str(e)}'
            }
        except requests.exceptions.Timeout:
            return {
                'sucesso': False,
                'erro': 'Timeout na consulta ao eSocial'
            }
        except Exception as e:
            logger.error(f"Erro ao consultar procurações: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': f'Erro inesperado: {str(e)}'
            }
        finally:
            # Limpar arquivos temporários
            if cert_pem_path and os.path.exists(cert_pem_path):
                try:
                    os.unlink(cert_pem_path)
                except:
                    pass
            if key_pem_path and os.path.exists(key_pem_path):
                try:
                    os.unlink(key_pem_path)
                except:
                    pass
    
    @staticmethod
    def _build_consulta_soap(cpf_titular: str) -> str:
        """Monta envelope SOAP para consulta de procurações"""
        
        # Limpar CPF (apenas números)
        cpf_limpo = ''.join(filter(str.isdigit, cpf_titular))
        
        soap = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" 
               xmlns:esoc="http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0">
    <soap:Header/>
    <soap:Body>
        <esoc:ConsultarProcuracao>
            <esoc:cpfOutorgado>{cpf_limpo}</esoc:cpfOutorgado>
        </esoc:ConsultarProcuracao>
    </soap:Body>
</soap:Envelope>"""
        
        return soap
    
    @staticmethod
    def _parse_resposta_procuracoes(xml_response: str) -> List[Dict]:
        """
        Faz parse da resposta XML do eSocial e extrai procurações
        
        Returns:
            Lista de dicionários com dados das procurações
        """
        
        procuracoes = []
        
        try:
            # Namespaces do eSocial
            namespaces = {
                'soap': 'http://schemas.xmlsoap.org/soap/envelope/',
                'esoc': 'http://www.esocial.gov.br/servicos/empregador/consultarProcuracao/v1_0_0'
            }
            
            root = ET.fromstring(xml_response)
            
            # Buscar procurações na resposta
            procuracoes_xml = root.findall('.//esoc:procuracao', namespaces)
            
            for proc_xml in procuracoes_xml:
                try:
                    # Extrair dados da procuração
                    procuracao = {
                        'cnpj_cpf_outorgante': proc_xml.findtext('esoc:cnpjCpfOutorgante', '', namespaces),
                        'nome_outorgante': proc_xml.findtext('esoc:nmRazaoOutorgante', '', namespaces),
                        'tipo_outorgante': 'PJ' if len(proc_xml.findtext('esoc:cnpjCpfOutorgante', '', namespaces)) == 14 else 'PF',
                        'numero_procuracao': proc_xml.findtext('esoc:nrProcuracao', '', namespaces),
                        'data_inicio': None,
                        'data_fim': None,
                        'tipos_eventos_autorizados': [],
                        'status': 'ativa'
                    }
                    
                    # Parse de datas
                    dt_inicio = proc_xml.findtext('esoc:dtInicio', '', namespaces)
                    if dt_inicio:
                        try:
                            procuracao['data_inicio'] = datetime.strptime(dt_inicio, '%Y-%m-%d').date()
                        except:
                            pass
                    
                    dt_fim = proc_xml.findtext('esoc:dtFim', '', namespaces)
                    if dt_fim:
                        try:
                            procuracao['data_fim'] = datetime.strptime(dt_fim, '%Y-%m-%d').date()
                        except:
                            pass
                    
                    # Extrair eventos autorizados
                    eventos = proc_xml.findall('.//esoc:evento', namespaces)
                    procuracao['tipos_eventos_autorizados'] = [
                        evt.text for evt in eventos if evt.text
                    ]
                    
                    # Verificar status (se expirada)
                    if procuracao['data_fim'] and procuracao['data_fim'] < date.today():
                        procuracao['status'] = 'expirada'
                    
                    procuracoes.append(procuracao)
                    
                except Exception as e:
                    logger.warning(f"Erro ao processar procuração individual: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Erro ao fazer parse da resposta: {e}", exc_info=True)
        
        return procuracoes
    
    @staticmethod
    def sincronizar_procuracoes_banco(
        certificado_id: int,
        cpf_titular: str,
        cert_path: str,
        cert_password: str,
        db_session,
        ambiente: str = 'producao-restrita'
    ) -> Dict:
        """
        Consulta procurações no eSocial e salva no banco de dados
        
        Args:
            certificado_id: ID do certificado no banco
            cpf_titular: CPF do titular
            cert_path: Caminho do certificado
            cert_password: Senha do certificado
            db_session: Sessão do SQLAlchemy
            ambiente: Ambiente eSocial
            
        Returns:
            {
                'sucesso': bool,
                'total_procuracoes': int,
                'novas': int,
                'atualizadas': int,
                'erro': str (se houver)
            }
        """
        
        from models import ProcuracaoEletronica
        import json
        
        # Consultar no eSocial
        resultado = ProcuracaoService.consultar_procuracoes_esocial(
            cpf_titular, cert_path, cert_password, ambiente
        )
        
        if not resultado['sucesso']:
            return resultado
        
        procuracoes_esocial = resultado['procuracoes']
        
        if not procuracoes_esocial:
            return {
                'sucesso': True,
                'total_procuracoes': 0,
                'novas': 0,
                'atualizadas': 0,
                'mensagem': 'Nenhuma procuração encontrada no eSocial'
            }
        
        novas = 0
        atualizadas = 0
        
        for proc_data in procuracoes_esocial:
            try:
                # Verificar se já existe no banco
                proc_existente = db_session.query(ProcuracaoEletronica).filter_by(
                    numero_procuracao=proc_data['numero_procuracao']
                ).first()
                
                # Converter lista de eventos para JSON
                eventos_json = json.dumps(proc_data['tipos_eventos_autorizados'])
                
                if proc_existente:
                    # Atualizar
                    proc_existente.nome_outorgante = proc_data['nome_outorgante']
                    proc_existente.data_inicio = proc_data['data_inicio']
                    proc_existente.data_fim = proc_data['data_fim']
                    proc_existente.tipos_eventos_autorizados = eventos_json
                    proc_existente.status = proc_data['status']
                    proc_existente.validada_em = datetime.now()
                    atualizadas += 1
                else:
                    # Criar nova
                    nova_proc = ProcuracaoEletronica(
                        certificado_id=certificado_id,
                        cnpj_cpf_outorgante=proc_data['cnpj_cpf_outorgante'],
                        nome_outorgante=proc_data['nome_outorgante'],
                        tipo_outorgante=proc_data['tipo_outorgante'],
                        numero_procuracao=proc_data['numero_procuracao'],
                        data_inicio=proc_data['data_inicio'],
                        data_fim=proc_data['data_fim'],
                        tipos_eventos_autorizados=eventos_json,
                        status=proc_data['status'],
                        validada_em=datetime.now()
                    )
                    db_session.add(nova_proc)
                    novas += 1
                
            except Exception as e:
                logger.error(f"Erro ao salvar procuração {proc_data.get('numero_procuracao')}: {e}")
                continue
        
        db_session.commit()
        
        return {
            'sucesso': True,
            'total_procuracoes': len(procuracoes_esocial),
            'novas': novas,
            'atualizadas': atualizadas
        }
