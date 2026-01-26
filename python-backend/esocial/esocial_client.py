"""
Cliente SOAP para comunicação com webservice eSocial
Implementa envio de lotes e consulta de protocolos
"""
from zeep import Client
from zeep.transports import Transport
from zeep.wsse.signature import Signature
from requests import Session
from lxml import etree
import os
from datetime import datetime
import pytz
from cryptography.hazmat.primitives.serialization import pkcs12, Encoding, PrivateFormat, NoEncryption
from cryptography.hazmat.backends import default_backend
import tempfile


class ESocialClient:
    """Cliente para comunicação com webservice eSocial via SOAP"""
    
    # URLs do webservice eSocial
    URLS = {
        'producao': {
            'envio': 'https://webservices.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
            'consulta': 'https://webservices.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
        },
        'producao_restrita': {
            'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
            'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
        },
        'homologacao': {
            'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
            'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
        }
    }
    
    def __init__(self, ambiente='homologacao'):
        """
        Inicializa o cliente eSocial
        
        Args:
            ambiente: 'producao', 'producao_restrita' ou 'homologacao'
        """
        self.ambiente = ambiente
        self.urls = self.URLS.get(ambiente, self.URLS['homologacao'])
        
    def _create_soap_client(self, servico, cert_path, cert_password):
        """
        Cria cliente SOAP com autenticação via certificado
        
        Args:
            servico: 'envio' ou 'consulta'
            cert_path: caminho do arquivo .pfx
            cert_password: senha do certificado
            
        Returns:
            Cliente SOAP configurado
        """
        # Carregar certificado .pfx
        with open(cert_path, 'rb') as f:
            pfx_data = f.read()
        
        # Extrair chave privada e certificado
        private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(
            pfx_data,
            cert_password.encode() if isinstance(cert_password, str) else cert_password,
            backend=default_backend()
        )
        
        # Criar arquivos temporários em formato PEM
        temp_cert = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
        temp_key = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
        
        try:
            # Escrever certificado em PEM
            cert_pem = certificate.public_bytes(Encoding.PEM)
            temp_cert.write(cert_pem)
            temp_cert.close()
            
            # Escrever chave privada em PEM
            key_pem = private_key.private_bytes(
                encoding=Encoding.PEM,
                format=PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=NoEncryption()
            )
            temp_key.write(key_pem)
            temp_key.close()
            
            # Configurar sessão HTTP com certificado
            session = Session()
            session.cert = (temp_cert.name, temp_key.name)
            # Desabilitar verificação SSL para homologação (certificados auto-assinados)
            session.verify = False
            
            # Suprimir avisos SSL
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            transport = Transport(session=session)
            
            # Criar cliente SOAP
            # Adicionar ?wsdl para WCF services
            url = self.urls[servico]
            if not url.endswith('?wsdl'):
                url = url + '?wsdl'
            client = Client(url, transport=transport)
            
            return client
            
        except Exception as e:
            # Limpar arquivos temporários em caso de erro
            try:
                os.unlink(temp_cert.name)
                os.unlink(temp_key.name)
            except:
                pass
            raise e
    
    def enviar_lote(self, xml_assinado_path, cert_path, cert_password, grupo='1', 
                    tp_insc_empregador='1', nr_insc_empregador='',
                    tp_insc_transmissor='1', nr_insc_transmissor=''):
        """
        Envia lote de eventos para eSocial
        
        Args:
            xml_assinado_path: caminho do XML assinado
            cert_path: caminho do certificado .pfx
            cert_password: senha do certificado
            grupo: grupo de envio (1 a 4)
            tp_insc_empregador: tipo de inscrição do empregador (1=CNPJ, 2=CPF)
            nr_insc_empregador: número da inscrição do empregador
            tp_insc_transmissor: tipo de inscrição do transmissor (1=CNPJ, 2=CPF)
            nr_insc_transmissor: número da inscrição do transmissor (deve ser do certificado)
            
        Returns:
            dict com protocolo, data/hora de recebimento e status
        """
        try:
            # Ler XML assinado
            with open(xml_assinado_path, 'r', encoding='utf-8') as f:
                xml_content = f.read()
            
            # Montar lote XML
            lote_xml = self._montar_lote_envio(
                xml_content, grupo, 
                tp_insc_empregador, nr_insc_empregador,
                tp_insc_transmissor, nr_insc_transmissor
            )
            
            # Preparar certificado para requisição
            with open(cert_path, 'rb') as f:
                pfx_data = f.read()
            
            # Extrair chave privada e certificado
            private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(
                pfx_data,
                cert_password.encode() if isinstance(cert_password, str) else cert_password,
                backend=default_backend()
            )
            
            # Criar arquivos temporários em formato PEM
            temp_cert = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            temp_key = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            
            try:
                # Escrever certificado em PEM
                cert_pem = certificate.public_bytes(Encoding.PEM)
                temp_cert.write(cert_pem)
                temp_cert.close()
                
                # Escrever chave privada em PEM
                key_pem = private_key.private_bytes(
                    encoding=Encoding.PEM,
                    format=PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=NoEncryption()
                )
                temp_key.write(key_pem)
                temp_key.close()
                
                # Fazer requisição SOAP HTTP direta
                import requests
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                
                url = self.urls['envio']
                
                # Envelope SOAP 1.1 (sem espaços extras no loteEventos)
                soap_envelope = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:EnviarLoteEventos>
         <v1:loteEventos>{lote_xml}</v1:loteEventos>
      </v1:EnviarLoteEventos>
   </soapenv:Body>
</soapenv:Envelope>"""
                
                headers = {
                    'Content-Type': 'text/xml; charset=utf-8',
                    'SOAPAction': 'http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0/ServicoEnviarLoteEventos/EnviarLoteEventos'
                }
                
                response = requests.post(
                    url,
                    data=soap_envelope.encode('utf-8'),
                    headers=headers,
                    cert=(temp_cert.name, temp_key.name),
                    verify=False,
                    timeout=60
                )
                
                # Verificar status HTTP e tentar parsear resposta mesmo com erro
                if response.status_code == 500:
                    # Erro 500 pode ter mensagem SOAP Fault com detalhes
                    try:
                        xml_resp = etree.fromstring(response.text.encode('utf-8'))
                        fault_string = xml_resp.xpath('//*[local-name()="faultstring"]/text()')
                        fault_detail = xml_resp.xpath('//*[local-name()="detail"]//text()')
                        
                        erro_msg = fault_string[0] if fault_string else 'Internal Server Error'
                        if fault_detail:
                            erro_msg += f' - Detalhes: {" ".join(fault_detail)}'
                        
                        return {
                            'sucesso': False,
                            'erro': f'Erro HTTP 500: {erro_msg}',
                            'detalhes': response.text[:2000]
                        }
                    except:
                        return {
                            'sucesso': False,
                            'erro': f'Erro HTTP 500: {response.reason}',
                            'detalhes': response.text[:2000] if response.text else 'Sem detalhes'
                        }
                
                elif response.status_code != 200:
                    return {
                        'sucesso': False,
                        'erro': f'Erro HTTP {response.status_code}: {response.reason}',
                        'detalhes': response.text[:1000] if response.text else 'Sem detalhes'
                    }
                
                # Parsear resposta
                resultado = self._parsear_resposta_envio(response.text)
                
                # Salvar arquivo de retorno
                if resultado.get('response_xml'):
                    retorno_path = self._salvar_retorno_envio(
                        xml_assinado_path, 
                        resultado['response_xml'],
                        resultado.get('protocolo')
                    )
                    resultado['retorno_path'] = retorno_path
                
                return resultado
                
            finally:
                # Limpar arquivos temporários
                try:
                    os.unlink(temp_cert.name)
                    os.unlink(temp_key.name)
                except:
                    pass
            
        except Exception as e:
            return {
                'sucesso': False,
                'erro': str(e),
                'detalhes': f'Erro ao enviar lote: {type(e).__name__}'
            }
    
    def _montar_lote_envio(self, xml_evento, grupo='1', 
                          tp_insc_empregador='1', nr_insc_empregador='',
                          tp_insc_transmissor='1', nr_insc_transmissor=''):
        """
        Monta estrutura de lote para envio
        
        Args:
            xml_evento: XML do evento assinado
            grupo: grupo de envio
            tp_insc_empregador: tipo de inscrição do empregador (1=CNPJ, 2=CPF)
            nr_insc_empregador: número da inscrição do empregador
            tp_insc_transmissor: tipo de inscrição do transmissor (1=CNPJ, 2=CPF)
            nr_insc_transmissor: número da inscrição do transmissor (certificado)
            
        Returns:
            String XML do lote completo SEM declaração XML (para inserir em SOAP)
        """
        # Remover declaração XML do evento se existir
        xml_evento_limpo = xml_evento.strip()
        if xml_evento_limpo.startswith('<?xml'):
            # Encontrar o final da declaração XML
            fim_declaracao = xml_evento_limpo.find('?>') + 2
            xml_evento_limpo = xml_evento_limpo[fim_declaracao:].strip()
        
        # Gerar ID único para o evento do lote
        # Formato: ID + tipo_insc + nr_insc + timestamp (AAAAMMDDHHMMSS) + sequencial
        timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
        
        # Usar número de inscrição do empregador limpo (sem pontuação)
        nr_insc_limpo = ''.join(filter(str.isdigit, nr_insc_empregador))
        
        # Gerar sequencial de 5 dígitos
        import random
        sequencial = str(random.randint(10000, 99999))
        
        # Montar ID: ID + tipo + CNPJ/CPF + timestamp + sequencial
        id_evento = f"ID{tp_insc_empregador}{nr_insc_limpo}{timestamp}{sequencial}"
        
        # Estrutura do lote eSocial
        lote_xml = f"""<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1">
    <envioLoteEventos grupo="{grupo}">
        <ideEmpregador>
            <tpInsc>{tp_insc_empregador}</tpInsc>
            <nrInsc>{nr_insc_empregador}</nrInsc>
        </ideEmpregador>
        <ideTransmissor>
            <tpInsc>{tp_insc_transmissor}</tpInsc>
            <nrInsc>{nr_insc_transmissor}</nrInsc>
        </ideTransmissor>
        <eventos>
            <evento Id="{id_evento}">
                {xml_evento_limpo}
            </evento>
        </eventos>
    </envioLoteEventos>
</eSocial>"""
        
        return lote_xml
    
    def _salvar_retorno_envio(self, xml_original_path, response_xml, protocolo=None):
        """
        Salva arquivo de retorno do eSocial no mesmo diretório do XML original
        
        Args:
            xml_original_path: caminho do XML enviado
            response_xml: XML de resposta do eSocial
            protocolo: número do protocolo (opcional)
            
        Returns:
            Caminho do arquivo de retorno salvo
        """
        try:
            # Extrair diretório e nome base do arquivo original
            dir_path = os.path.dirname(xml_original_path)
            base_name = os.path.basename(xml_original_path)
            
            # Remover extensão .xml e sufixos como _ASSINADO
            nome_sem_ext = base_name.replace('.xml', '').replace('_ASSINADO', '')
            
            # Montar nome do arquivo de retorno
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            if protocolo:
                retorno_nome = f"{nome_sem_ext}_RETORNO_{protocolo}_{timestamp}.xml"
            else:
                retorno_nome = f"{nome_sem_ext}_RETORNO_{timestamp}.xml"
            
            retorno_path = os.path.join(dir_path, retorno_nome)
            
            # Formatar XML para melhor legibilidade
            try:
                xml_tree = etree.fromstring(response_xml.encode('utf-8'))
                formatted_xml = etree.tostring(
                    xml_tree,
                    pretty_print=True,
                    xml_declaration=True,
                    encoding='UTF-8'
                ).decode('utf-8')
            except:
                # Se falhar ao parsear, salvar como está
                formatted_xml = response_xml
            
            # Salvar arquivo
            with open(retorno_path, 'w', encoding='utf-8') as f:
                f.write(formatted_xml)
            
            return retorno_path
            
        except Exception as e:
            print(f"Erro ao salvar retorno: {e}")
            return None
    
    def _parsear_resposta_envio(self, response):
        """
        Parseia resposta do envio de lote
        
        Args:
            response: resposta SOAP do webservice (string ou objeto)
            
        Returns:
            dict com dados do protocolo
        """
        try:
            # Verificar se resposta está vazia
            if not response or (isinstance(response, str) and not response.strip()):
                return {
                    'sucesso': False,
                    'erro': 'Resposta vazia do webservice eSocial'
                }
            
            # Converter resposta para string se necessário
            response_text = response if isinstance(response, str) else str(response)
            
            # Parse do XML
            xml_response = etree.fromstring(response_text.encode('utf-8'))
            
            # Namespaces SOAP e eSocial
            namespaces = {
                'soap': 'http://www.w3.org/2003/05/soap-envelope',
                's': 'http://schemas.xmlsoap.org/soap/envelope/',
                'ns': 'http://www.esocial.gov.br/schema/lote/eventos/envio/retornoEnvio/v1_1_1',
                'ret': 'http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/retorno/v1_1_0'
            }
            
            # Tentar extrair dados com diferentes namespaces
            status = (
                xml_response.xpath('//ns:cdResposta/text()', namespaces=namespaces) or
                xml_response.xpath('//ret:cdResposta/text()', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="cdResposta"]/text()')
            )
            
            descricao = (
                xml_response.xpath('//ns:descResposta/text()', namespaces=namespaces) or
                xml_response.xpath('//ret:descResposta/text()', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="descResposta"]/text()')
            )
            
            protocolo = (
                xml_response.xpath('//ns:protocoloEnvio/text()', namespaces=namespaces) or
                xml_response.xpath('//ret:protocoloEnvio/text()', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="protocoloEnvio"]/text()') or
                xml_response.xpath('//*[local-name()="nrProtocolo"]/text()') or
                xml_response.xpath('//*[local-name()="nrRecibo"]/text()')
            )
            
            dh_recepcao = (
                xml_response.xpath('//ns:dhRecepcao/text()', namespaces=namespaces) or
                xml_response.xpath('//ret:dhRecepcao/text()', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="dhRecepcao"]/text()')
            )
            
            # Verificar se há ocorrências (erros)
            ocorrencias = (
                xml_response.xpath('//ns:ocorrencias/ns:ocorrencia', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="ocorrencia"]')
            )
            
            erros = []
            for ocorr in ocorrencias:
                codigo = (
                    ocorr.xpath('.//ns:codigo/text()', namespaces=namespaces) or
                    ocorr.xpath('.//*[local-name()="codigo"]/text()')
                )
                descr = (
                    ocorr.xpath('.//ns:descricao/text()', namespaces=namespaces) or
                    ocorr.xpath('.//*[local-name()="descricao"]/text()')
                )
                if codigo and descr:
                    erros.append(f"{codigo[0]}: {descr[0]}")
            
            return {
                'sucesso': status[0] == '201' if status else False,  # 201 = Lote recebido com sucesso
                'codigo_resposta': status[0] if status else None,
                'descricao': descricao[0] if descricao else None,
                'protocolo': protocolo[0] if protocolo else None,
                'dh_recepcao': dh_recepcao[0] if dh_recepcao else None,
                'ocorrencias': erros if erros else None,
                'response_xml': response_text  # Para debug
            }
            
        except Exception as e:
            return {
                'sucesso': False,
                'erro': f'Erro ao parsear resposta: {str(e)}',
                'response_raw': response if isinstance(response, str) else str(response)
            }
    
    def consultar_lote(self, protocolo, cert_path, cert_password):
        """
        Consulta protocolo de lote enviado usando requests (sem zeep que tem problema com Any)
        
        Args:
            protocolo: número do protocolo retornado no envio
            cert_path: caminho do certificado .pfx
            cert_password: senha do certificado
            
        Returns:
            dict com resultado do processamento
        """
        try:
            # Preparar certificado
            with open(cert_path, 'rb') as f:
                pfx_data = f.read()
            
            private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(
                pfx_data,
                cert_password.encode() if isinstance(cert_password, str) else cert_password,
                backend=default_backend()
            )
            
            temp_cert = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            temp_key = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            
            try:
                # Escrever certificado e chave em PEM
                cert_pem = certificate.public_bytes(Encoding.PEM)
                temp_cert.write(cert_pem)
                temp_cert.close()
                
                key_pem = private_key.private_bytes(
                    encoding=Encoding.PEM,
                    format=PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=NoEncryption()
                )
                temp_key.write(key_pem)
                temp_key.close()
                
                # Fazer requisição SOAP de consulta usando requests
                import requests
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                
                url = self.urls['consulta']
                if url.endswith('?wsdl'):
                    url = url[:-5]  # Remover ?wsdl
                
                # Envelope SOAP para consulta
                soap_envelope = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/consulta/retornoProcessamento/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:ConsultarLoteEventos>
         <v1:consulta>
            <eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/consulta/retornoProcessamento/v1_0_0">
               <consultaLoteEventos>
                  <protocoloEnvio>{protocolo}</protocoloEnvio>
               </consultaLoteEventos>
            </eSocial>
         </v1:consulta>
      </v1:ConsultarLoteEventos>
   </soapenv:Body>
</soapenv:Envelope>"""
                
                headers = {
                    'Content-Type': 'text/xml; charset=utf-8',
                    'SOAPAction': 'http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/consulta/retornoProcessamento/v1_1_0/ServicoConsultarLoteEventos/ConsultarLoteEventos'
                }
                
                response = requests.post(
                    url,
                    data=soap_envelope.encode('utf-8'),
                    headers=headers,
                    cert=(temp_cert.name, temp_key.name),
                    verify=False,
                    timeout=60
                )
                
                if response.status_code != 200:
                    return {
                        'sucesso': False,
                        'erro': f'Erro HTTP {response.status_code}: {response.reason}',
                        'detalhes': response.text[:1000] if response.text else 'Sem detalhes'
                    }
                
                # Parsear resposta XML
                xml_response = etree.fromstring(response.text.encode('utf-8'))
                
                # Extrair status
                status = xml_response.xpath('//*[local-name()="cdResposta"]/text()')
                descricao = xml_response.xpath('//*[local-name()="descResposta"]/text()')
                recibos = xml_response.xpath('//*[local-name()="nrRecibo"]/text()')
                
                # Extrair ocorrências
                ocorrencias_lista = []
                ocorrencias = xml_response.xpath('//*[local-name()="ocorrencia"]')
                for oc in ocorrencias:
                    codigo = oc.xpath('.//*[local-name()="codigo"]/text()')
                    desc_oc = oc.xpath('.//*[local-name()="descricao"]/text()')
                    if codigo and desc_oc:
                        ocorrencias_lista.append(f"{codigo[0]}: {desc_oc[0]}")
                
                return {
                    'sucesso': status[0] == '201' if status else False,
                    'codigo_resposta': status[0] if status else None,
                    'descricao': descricao[0] if descricao else None,
                    'recibos': recibos if recibos else None,
                    'ocorrencias': ocorrencias_lista if ocorrencias_lista else None,
                    'xml_resposta': response.text
                }
                
            finally:
                # Limpar arquivos temporários
                try:
                    os.unlink(temp_cert.name)
                    os.unlink(temp_key.name)
                except:
                    pass
            
        except Exception as e:
            return {
                'sucesso': False,
                'erro': str(e),
                'detalhes': f'Erro ao consultar lote: {type(e).__name__}'
            }
    
    def _parsear_resposta_consulta(self, response):
        """
        Parseia resposta da consulta de lote
        
        Args:
            response: resposta SOAP do webservice
            
        Returns:
            dict com status do processamento
        """
        try:
            # Converter resposta para XML
            if hasattr(response, '_raw_response'):
                xml_response = etree.fromstring(response._raw_response)
            else:
                xml_response = etree.fromstring(str(response))
            
            # Extrair dados do retorno
            ns = {'ns': 'http://www.esocial.gov.br/schema/lote/eventos/envio/retornoProcessamento/v1_1_1'}
            
            status = xml_response.xpath('//ns:cdResposta/text()', namespaces=ns)
            descricao = xml_response.xpath('//ns:descResposta/text()', namespaces=ns)
            
            # Verificar recibo(s) de evento
            recibos = xml_response.xpath('//ns:evento/ns:nrRecibo/text()', namespaces=ns)
            
            # Verificar ocorrências
            ocorrencias = xml_response.xpath('//ns:ocorrencias/ns:ocorrencia', namespaces=ns)
            erros = []
            for ocorr in ocorrencias:
                codigo = ocorr.xpath('.//ns:codigo/text()', namespaces=ns)
                descr = ocorr.xpath('.//ns:descricao/text()', namespaces=ns)
                if codigo and descr:
                    erros.append(f"{codigo[0]}: {descr[0]}")
            
            return {
                'sucesso': status[0] == '201' if status else False,  # 201 = Processado com sucesso
                'codigo_resposta': status[0] if status else None,
                'descricao': descricao[0] if descricao else None,
                'recibos': recibos if recibos else None,
                'ocorrencias': erros if erros else None
            }
            
        except Exception as e:
            return {
                'sucesso': False,
                'erro': f'Erro ao parsear resposta de consulta: {str(e)}'
            }
    
    def consultar_e_baixar_s5501(self, protocolo, xml_original_path, cert_path, cert_password, 
                                  tp_insc_empregador='1', nr_insc_empregador=''):
        """
        Consulta o protocolo e baixa automaticamente o retorno S-5501 se disponível
        
        Args:
            protocolo: número do protocolo retornado no envio
            xml_original_path: caminho do XML original enviado (para salvar retorno com nome correto)
            cert_path: caminho do certificado .pfx
            cert_password: senha do certificado
            tp_insc_empregador: tipo de inscrição do empregador (1=CNPJ, 2=CPF)
            nr_insc_empregador: número da inscrição do empregador
            
        Returns:
            dict com status e caminho do arquivo S-5501 baixado
        """
        try:
            # Preparar certificado para requisição
            with open(cert_path, 'rb') as f:
                pfx_data = f.read()
            
            private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(
                pfx_data,
                cert_password.encode() if isinstance(cert_password, str) else cert_password,
                backend=default_backend()
            )
            
            temp_cert = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            temp_key = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pem')
            
            try:
                # Escrever certificado e chave em PEM
                cert_pem = certificate.public_bytes(Encoding.PEM)
                temp_cert.write(cert_pem)
                temp_cert.close()
                
                key_pem = private_key.private_bytes(
                    encoding=Encoding.PEM,
                    format=PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=NoEncryption()
                )
                temp_key.write(key_pem)
                temp_key.close()
                
                # Fazer requisição SOAP de consulta
                import requests
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                
                url = self.urls['consulta'].replace('?wsdl', '')  # Remover ?wsdl da URL
                
                # Envelope SOAP para consulta - v1_1_0 no serviço, v1_0_0 no schema (como eSocial exige)
                soap_envelope = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/consulta/retornoProcessamento/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:ConsultarLoteEventos>
         <v1:consulta>
            <eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/consulta/retornoProcessamento/v1_0_0">
               <consultaLoteEventos>
                  <protocoloEnvio>{protocolo}</protocoloEnvio>
               </consultaLoteEventos>
            </eSocial>
         </v1:consulta>
      </v1:ConsultarLoteEventos>
   </soapenv:Body>
</soapenv:Envelope>"""
                
                headers = {
                    'Content-Type': 'text/xml; charset=utf-8',
                    'SOAPAction': 'http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/consulta/retornoProcessamento/v1_1_0/ServicoConsultarLoteEventos/ConsultarLoteEventos'
                }
                
                response = requests.post(
                    url,
                    data=soap_envelope.encode('utf-8'),
                    headers=headers,
                    cert=(temp_cert.name, temp_key.name),
                    verify=False,
                    timeout=60
                )
                
                if response.status_code != 200:
                    return {
                        'sucesso': False,
                        'erro': f'Erro HTTP {response.status_code}: {response.reason}',
                        'detalhes': response.text[:1000] if response.text else 'Sem detalhes'
                    }
                
                # Parsear resposta
                xml_response = etree.fromstring(response.text.encode('utf-8'))
                
                # LOG COMPLETO para debug (salvar em arquivo após 3 dias)
                import logging
                logger_debug = logging.getLogger('ESocialClient.Debug')
                
                # Salvar XML completo da resposta em arquivo para análise
                debug_file = f"debug_esocial_response_{protocolo[-10:]}.xml"
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(etree.tostring(xml_response, pretty_print=True, encoding='unicode'))
                logger_debug.info(f"Resposta completa salva em: {debug_file}")
                
                # Procurar pelo evento S-5501 no retorno
                # O eSocial retorna um evtTribProcTrab dentro do retornoProcessamentoLoteEventos
                s5501_elem = xml_response.xpath('//*[local-name()="evtTribProcTrab"]')
                
                if not s5501_elem:
                    # Lote ainda não processado ou sem S-5501
                    status = xml_response.xpath('//*[local-name()="cdResposta"]/text()')
                    descricao = xml_response.xpath('//*[local-name()="descResposta"]/text()')
                    
                    # Verificar se há ocorrências/erros que indicam rejeição
                    ocorrencias = xml_response.xpath('//*[local-name()="ocorrencias"]')
                    erros = xml_response.xpath('//*[local-name()="erro"]')
                    
                    # Extrair ocorrências detalhadas (tipo, código, descrição)
                    ocorrencias_lista = []
                    for oc_elem in ocorrencias:
                        ocorrencia_items = oc_elem.xpath('.//*[local-name()="ocorrencia"]')
                        for item in ocorrencia_items:
                            tipo = item.xpath('.//*[local-name()="tipo"]/text()')
                            codigo = item.xpath('.//*[local-name()="codigo"]/text()')
                            descricao_oc = item.xpath('.//*[local-name()="descricao"]/text()')
                            
                            ocorrencias_lista.append({
                                'tipo': tipo[0] if tipo else None,
                                'codigo': codigo[0] if codigo else None,
                                'descricao': descricao_oc[0] if descricao_oc else None
                            })
                    
                    # Log detalhado da resposta para debug
                    import logging
                    logger = logging.getLogger('ESocialClient')
                    logger.info(f"Resposta completa do eSocial para protocolo {protocolo}:")
                    logger.info(f"Status: {status[0] if status else 'N/A'}")
                    logger.info(f"Descrição: {descricao[0] if descricao else 'N/A'}")
                    
                    if ocorrencias_lista:
                        logger.warning(f"⚠️  Ocorrências encontradas: {len(ocorrencias_lista)}")
                        for oc in ocorrencias_lista:
                            logger.warning(f"   Tipo {oc['tipo']} - Código {oc['codigo']}: {oc['descricao']}")
                    
                    if erros:
                        logger.error(f"❌ Erros encontrados: {len(erros)}")
                        for err in erros:
                            logger.error(f"   {etree.tostring(err, encoding='unicode')}")
                    
                    logger.debug(f"XML completo: {etree.tostring(xml_response, pretty_print=True, encoding='unicode')[:2000]}")
                    
                    # Se há erros ou ocorrências tipo 1 (erro), considerar como rejeição
                    erros_criticos = [oc for oc in ocorrencias_lista if oc['tipo'] == '1']
                    
                    if erros or erros_criticos:
                        mensagens_erro = []
                        
                        # Adicionar erros do XML
                        if erros:
                            mensagens_erro.extend([e.text for e in erros if e.text])
                        
                        # Adicionar ocorrências críticas
                        for oc in erros_criticos:
                            msg = f"Código {oc['codigo']}: {oc['descricao']}"
                            mensagens_erro.append(msg)
                        
                        return {
                            'sucesso': False,
                            'rejeitado': True,
                            'mensagem': 'Lote rejeitado pelo eSocial',
                            'detalhes': ' | '.join(mensagens_erro) if mensagens_erro else 'Verifique o portal eSocial',
                            'ocorrencias': ocorrencias_lista,
                            'resposta_completa': {
                                'cd_resposta': status[0] if status else None,
                                'desc_resposta': descricao[0] if descricao else None,
                                'erros': mensagens_erro,
                                'ocorrencias': ocorrencias_lista
                            }
                        }
                    
                    # Se há ocorrências tipo 2 (aviso), retornar mas não como rejeição
                    avisos = [oc for oc in ocorrencias_lista if oc['tipo'] == '2']
                    
                    return {
                        'sucesso': False,
                        'processando': status[0] if status else None,
                        'mensagem': descricao[0] if descricao else 'Lote ainda em processamento ou S-5501 não disponível',
                        'detalhes': 'Aguarde alguns minutos e tente novamente',
                        'ocorrencias': ocorrencias_lista,
                        'avisos': avisos,
                        'resposta_completa': {
                            'cd_resposta': status[0] if status else None,
                            'desc_resposta': descricao[0] if descricao else None,
                            'ocorrencias': ocorrencias_lista
                        }
                    }
                
                # Extrair o XML do S-5501
                s5501_xml = etree.tostring(
                    s5501_elem[0],
                    pretty_print=True,
                    xml_declaration=True,
                    encoding='UTF-8'
                ).decode('utf-8')
                
                # Salvar arquivo S-5501
                s5501_path = self._salvar_retorno_s5501(
                    xml_original_path,
                    s5501_xml
                )
                
                return {
                    'sucesso': True,
                    'mensagem': 'Retorno S-5501 baixado com sucesso',
                    's5501_path': s5501_path,
                    'protocolo': protocolo
                }
                
            finally:
                # Limpar arquivos temporários
                try:
                    os.unlink(temp_cert.name)
                    os.unlink(temp_key.name)
                except:
                    pass
            
        except Exception as e:
            return {
                'sucesso': False,
                'erro': str(e),
                'detalhes': f'Erro ao consultar e baixar S-5501: {type(e).__name__}'
            }
    
    def _salvar_retorno_s5501(self, xml_original_path, s5501_xml):
        """
        Salva arquivo de retorno S-5501 no mesmo diretório do XML original
        
        Args:
            xml_original_path: caminho do XML enviado
            s5501_xml: XML do evento S-5501
            
        Returns:
            Caminho do arquivo S-5501 salvo
        """
        try:
            dir_path = os.path.dirname(xml_original_path)
            base_name = os.path.basename(xml_original_path)
            
            nome_sem_ext = base_name.replace('.xml', '').replace('_ASSINADO', '')
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            s5501_nome = f"{nome_sem_ext}_RETORNO_S5501_{timestamp}.xml"
            
            s5501_path = os.path.join(dir_path, s5501_nome)
            
            with open(s5501_path, 'w', encoding='utf-8') as f:
                f.write(s5501_xml)
            
            return s5501_path
            
        except Exception as e:
            print(f"Erro ao salvar S-5501: {e}")
            return None

