"""
Cliente SOAP para comunicação com webservice eSocial
Implementa envio de lotes e consulta de protocolos
"""
import logging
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
                import re
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                
                url = self.urls['envio']
                
                # 🔥 REMOVER declaração <?xml do lote (senão fica duplicada no SOAP)
                lote_xml_sem_declaracao = re.sub(r'<\?xml[^?]+\?>\s*', '', lote_xml)
                
                # Envelope SOAP 1.1 (sem espaços extras no loteEventos)
                soap_envelope = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:EnviarLoteEventos>
         <v1:loteEventos>{lote_xml_sem_declaracao}</v1:loteEventos>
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
        
        # 🔥 CORREÇÃO CRÍTICA: Manter o envelope <eSocial> do evento INTACTO!
        # O XSD declara <eSocial> como elemento raiz — NÃO <evtProcTrab> diretamente.
        # SERPRO rejeita com Error 402 "evtProcTrab element is not declared" se 
        # o <eSocial> wrapper for removido.
        #
        # XML assinado: <eSocial xmlns="NS_EVENTO"><evtProcTrab>...</evtProcTrab><Signature>...</Signature></eSocial>
        # Lote precisa: <evento><eSocial xmlns="NS_EVENTO"><evtProcTrab>...</evtProcTrab><Signature>...</Signature></eSocial></evento>
        # 
        # Ou seja: o XML assinado vai INTEIRO dentro de <evento>, apenas sem <?xml?>
        
        xml_evento_final = xml_evento_limpo
        
        print(f"🔍 DEBUG: Primeiros 300 chars do evento no lote:\n{xml_evento_final[:300]}")
        
        # Gerar ID único para o evento do lote
        # Formato: ID + tipo_insc + nr_insc + timestamp (AAAAMMDDHHMMSS) + sequencial
        timestamp = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
        
        # EXTRAÇÃO DO ID: Extrair ID do evento (evtProcTrab ou evtContProc)
        import re
        import logging
        
        # Obter ID diretamente do XML string (funciona para S-2500 e S-2501)
        id_match = re.search(r'<evt\w+[^>]*\s+Id="([^"]+)"', xml_evento_final)
        id_evt_interno = id_match.group(1) if id_match else None
        
        if id_evt_interno:
            print(f"✅ ID do evento interno: {id_evt_interno}")
            logging.info(f"✅ ID do evento interno: {id_evt_interno}")
        else:
            id_evt_interno = None
            logging.warning("⚠️ ID não encontrado no XML do evento")
        
        # 🎯 ID do <evento> no lote - DEVE SER IGUAL ao Id do evento interno (evtProcTrab/evtContProc)
        # SERPRO erro 555: "A tag evento do lote contém na tag conteúdo um evento cujo identificador é diferente deste"
        if id_evt_interno:
            id_evento = id_evt_interno
            logging.info(f"📋 Usando ID do evento interno para o lote: {id_evento}")
        else:
            # Fallback: gerar ID se não encontrou no XML (não deve acontecer)
            nr_insc_limpo = ''.join(filter(str.isdigit, nr_insc_empregador))[-14:]
            timestamp_curto = datetime.now(pytz.timezone('America/Sao_Paulo')).strftime('%Y%m%d%H%M%S')
            import random
            sequencial = str(random.randint(10000, 99999))
            id_evento = f"ID{tp_insc_empregador}{nr_insc_limpo}{timestamp_curto}{sequencial}"
            if len(id_evento) > 36:
                id_evento = id_evento[:36]
            logging.warning(f"⚠️ ID interno não encontrado, gerado novo: {id_evento}")
        
        print(f"📋 ID do <evento> no lote: {id_evento} (tamanho: {len(id_evento)})")
        logging.info(f"📋 ID do <evento> no lote: {id_evento} (tamanho: {len(id_evento)})")
        
        # 🔥 MONTAR LOTE COMO STRING (evita problemas de namespace)
        lote_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1">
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
                {xml_evento_final}
            </evento>
        </eventos>
    </envioLoteEventos>
</eSocial>'''
        
        # DEBUG: Salvar XML do lote completo
        try:
            debug_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "debug")
            os.makedirs(debug_dir, exist_ok=True)
            lote_file = os.path.join(debug_dir, f"debug_lote_enviado_{timestamp}.xml")
            with open(lote_file, 'w', encoding='utf-8') as f:
                f.write(lote_xml)
            print(f"💾 Lote salvo em: {lote_file}")
        except Exception as e:
            print(f"⚠️ Erro ao salvar lote: {e}")
        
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
            
            # 🔍 DEBUG - Salvar resposta quando houver erro (status != 201)
            if status and status[0] != '201':
                import datetime
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                debug_dir = os.path.join(os.path.dirname(__file__), '..', '_debug_xml')
                os.makedirs(debug_dir, exist_ok=True)
                debug_file = os.path.join(debug_dir, f"debug_erro_envio_{status[0]}_{timestamp}.xml")
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(response_text)
                logging.info(f"💾 Resposta de ERRO ENVIO salva em: {debug_file}")
                
                # 🔍 PRINT COMPLETO DA RESPOSTA NO TERMINAL
                print("\n" + "="*80)
                print(f"🔴 ERRO {status[0]} - RESPOSTA COMPLETA DO ESOCIAL:")
                print("="*80)
                print(response_text)
                print("="*80 + "\n")
            
            # Verificar se há ocorrências (erros)
            ocorrencias = (
                xml_response.xpath('//ns:ocorrencias/ns:ocorrencia', namespaces=namespaces) or
                xml_response.xpath('//*[local-name()="ocorrencia"]')
            )
            
            erros = []
            erros_estruturados = []
            for ocorr in ocorrencias:
                tipo = (
                    ocorr.xpath('.//ns:tipo/text()', namespaces=namespaces) or
                    ocorr.xpath('.//*[local-name()="tipo"]/text()')
                )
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
                    erros_estruturados.append({
                        'tipo': tipo[0] if tipo else '1',
                        'codigo': codigo[0],
                        'descricao': descr[0]
                    })
            
            return {
                'sucesso': status[0] == '201' if status else False,  # 201 = Lote recebido com sucesso
                'codigo_resposta': status[0] if status else None,
                'descricao': descricao[0] if descricao else None,
                'protocolo': protocolo[0] if protocolo else None,
                'dh_recepcao': dh_recepcao[0] if dh_recepcao else None,
                'ocorrencias': erros if erros else None,
                'ocorrencias_estruturadas': erros_estruturados if erros_estruturados else None,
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
                
                # ===== EXTRAIR STATUS DO LOTE (nível do lote) =====
                # O <status> direto do <retornoProcessamentoLoteEventos>
                lote_status_nodes = xml_response.xpath(
                    '//*[local-name()="retornoProcessamentoLoteEventos"]/*[local-name()="status"]/*[local-name()="cdResposta"]/text()'
                )
                lote_desc_nodes = xml_response.xpath(
                    '//*[local-name()="retornoProcessamentoLoteEventos"]/*[local-name()="status"]/*[local-name()="descResposta"]/text()'
                )
                lote_status = lote_status_nodes[0] if lote_status_nodes else None
                lote_desc = lote_desc_nodes[0] if lote_desc_nodes else None
                
                # ===== EXTRAIR STATUS DO EVENTO (nível do evento individual) =====
                # O <processamento>/<cdResposta> dentro de <retornoEvento>
                evento_status_nodes = xml_response.xpath(
                    '//*[local-name()="retornoEventos"]//*[local-name()="processamento"]/*[local-name()="cdResposta"]/text()'
                )
                evento_desc_nodes = xml_response.xpath(
                    '//*[local-name()="retornoEventos"]//*[local-name()="processamento"]/*[local-name()="descResposta"]/text()'
                )
                evento_status = evento_status_nodes[0] if evento_status_nodes else None
                evento_desc = evento_desc_nodes[0] if evento_desc_nodes else None
                
                recibos = xml_response.xpath('//*[local-name()="nrRecibo"]/text()')
                
                # Determinar código e descrição reais para retorno
                # Se o lote foi processado (201) mas o evento tem erro, usar o status do EVENTO
                if lote_status == '201' and evento_status and evento_status != '201':
                    codigo_final = evento_status
                    descricao_final = evento_desc or lote_desc
                    sucesso = False
                    logging.warning(f"⚠️ Lote processado (201) mas EVENTO rejeitado com código {evento_status}: {evento_desc}")
                elif lote_status:
                    codigo_final = lote_status
                    descricao_final = lote_desc
                    sucesso = lote_status == '201' and (not evento_status or evento_status == '201')
                else:
                    # Fallback: usar qualquer cdResposta encontrado
                    all_status = xml_response.xpath('//*[local-name()="cdResposta"]/text()')
                    all_desc = xml_response.xpath('//*[local-name()="descResposta"]/text()')
                    codigo_final = all_status[0] if all_status else None
                    descricao_final = all_desc[0] if all_desc else None
                    sucesso = codigo_final == '201' if codigo_final else False
                
                # 🔍 DEBUG - Salvar resposta completa quando houver erro (lote ou evento)
                if not sucesso:
                    import datetime
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    debug_file = f"_debug_xml/debug_erro_{codigo_final}_{timestamp}.xml"
                    with open(debug_file, 'w', encoding='utf-8') as f:
                        f.write(response.text)
                    logging.info(f"💾 Resposta de erro salva em: {debug_file}")
                
                # Extrair ocorrências (todas do XML)
                ocorrencias_lista = []
                ocorrencias = xml_response.xpath('//*[local-name()="ocorrencia"]')
                for oc in ocorrencias:
                    tipo = oc.xpath('.//*[local-name()="tipo"]/text()')
                    codigo = oc.xpath('.//*[local-name()="codigo"]/text()')
                    desc_oc = oc.xpath('.//*[local-name()="descricao"]/text()')
                    if codigo and desc_oc:
                        tipo_str = f"Tipo {tipo[0]} - " if tipo else ""
                        ocorrencias_lista.append(f"{tipo_str}Codigo {codigo[0]}: {desc_oc[0]}")
                
                return {
                    'sucesso': sucesso,
                    'codigo_resposta': codigo_final,
                    'descricao': descricao_final,
                    'codigo_lote': lote_status,
                    'descricao_lote': lote_desc,
                    'codigo_evento': evento_status,
                    'descricao_evento': evento_desc,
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
                import os
                logger = logging.getLogger('ESocialClient')
                logger_debug = logging.getLogger('ESocialClient.Debug')
                
                # Criar diretório debug se não existir
                debug_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "debug")
                os.makedirs(debug_dir, exist_ok=True)
                
                # Salvar XML completo da resposta em arquivo para análise
                protocolo_sufixo = protocolo[-10:]
                debug_file = os.path.join(debug_dir, f"debug_esocial_response_{protocolo_sufixo}.xml")
                
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(etree.tostring(xml_response, pretty_print=True, encoding='unicode'))
                logger_debug.info(f"Resposta completa salva em: {debug_file}")
                
                # LIMPEZA AUTOMÁTICA: Manter apenas os 2 últimos arquivos debug por protocolo
                try:
                    import glob
                    from pathlib import Path
                    
                    # Buscar todos os arquivos debug deste protocolo
                    pattern = os.path.join(debug_dir, f"debug_esocial_response_{protocolo_sufixo}*.xml")
                    arquivos_debug = glob.glob(pattern)
                    
                    # Ordenar por data de modificação (mais recente primeiro)
                    arquivos_debug.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                    
                    # Deletar arquivos além dos 2 mais recentes
                    if len(arquivos_debug) > 2:
                        for arquivo_antigo in arquivos_debug[2:]:
                            try:
                                os.remove(arquivo_antigo)
                                logger_debug.info(f"🗑️ Debug antigo removido: {Path(arquivo_antigo).name}")
                            except Exception as e:
                                logger_debug.warning(f"Erro ao remover {arquivo_antigo}: {e}")
                        
                        logger_debug.info(f"✅ Mantidos {min(2, len(arquivos_debug))} arquivo(s) debug mais recente(s)")
                except Exception as e:
                    logger_debug.warning(f"Erro na limpeza automática de debug: {e}")
                
                # Procurar pelo evento totalizador no retorno
                # S-5501 (evtTribProcTrab) = retorno de S-2501 (tributos)
                # S-5503 (evtFGTSProcTrab) = retorno de S-2500 (FGTS processo trabalhista)
                s5501_elem = xml_response.xpath('//*[local-name()="evtTribProcTrab"]')
                tipo_retorno = 'S5501'
                
                if not s5501_elem:
                    # Tentar S-5503 (retorno FGTS de processo trabalhista - S-2500)
                    s5501_elem = xml_response.xpath('//*[local-name()="evtFGTSProcTrab"]')
                    if s5501_elem:
                        tipo_retorno = 'S5503'
                        logger.info(f"📋 Encontrado retorno S-5503 (FGTS Processo Trabalhista)")
                
                if not s5501_elem:
                    # Lote ainda não processado ou sem S-5501
                    status = xml_response.xpath('//*[local-name()="cdResposta"]/text()')
                    descricao = xml_response.xpath('//*[local-name()="descResposta"]/text()')
                    
                    # IMPORTANTE: Verificar processamento do EVENTO individual (dentro de retornoEvento)
                    # O status do LOTE pode ser 201 (sucesso), mas o EVENTO pode estar rejeitado!
                    processamento_evento = xml_response.xpath('//*[local-name()="retornoEvento"]//*[local-name()="processamento"]')
                    
                    if processamento_evento:
                        cd_evento = xml_response.xpath('//*[local-name()="retornoEvento"]//*[local-name()="processamento"]/*[local-name()="cdResposta"]/text()')
                        desc_evento = xml_response.xpath('//*[local-name()="retornoEvento"]//*[local-name()="processamento"]/*[local-name()="descResposta"]/text()')
                        
                        # Códigos de erro do eSocial (4xx = erro, 2xx = sucesso)
                        if cd_evento and cd_evento[0].startswith('4'):
                            # EVENTO REJEITADO!
                            logger.error(f"❌ EVENTO REJEITADO - Código {cd_evento[0]}: {desc_evento[0] if desc_evento else 'Erro desconhecido'}")
                            
                            # Extrair ocorrências DETALHADAS de dentro de <processamento><ocorrencias>
                            ocorrencias_detalhadas = []
                            proc_ocorrencias = xml_response.xpath('//*[local-name()="retornoEvento"]//*[local-name()="processamento"]//*[local-name()="ocorrencia"]')
                            for oc_item in proc_ocorrencias:
                                tipo_oc = oc_item.xpath('.//*[local-name()="tipo"]/text()')
                                codigo_oc = oc_item.xpath('.//*[local-name()="codigo"]/text()')
                                descricao_oc = oc_item.xpath('.//*[local-name()="descricao"]/text()')
                                loc_oc = oc_item.xpath('.//*[local-name()="localizacao"]/text()')
                                if codigo_oc:
                                    ocorrencias_detalhadas.append({
                                        'tipo': tipo_oc[0] if tipo_oc else '1',
                                        'codigo': codigo_oc[0],
                                        'descricao': descricao_oc[0] if descricao_oc else 'Sem descrição',
                                        'localizacao': loc_oc[0] if loc_oc else None
                                    })
                                    logger.error(f"   📋 Ocorrência: Tipo {tipo_oc[0] if tipo_oc else '?'} - Código {codigo_oc[0]}: {descricao_oc[0] if descricao_oc else '?'}")
                            
                            # Se não encontrou ocorrências detalhadas, usar o código principal
                            if not ocorrencias_detalhadas:
                                ocorrencias_detalhadas = [{
                                    'tipo': '1',
                                    'codigo': cd_evento[0],
                                    'descricao': desc_evento[0] if desc_evento else 'Erro desconhecido'
                                }]
                            
                            # Descrição mais útil: usar primeira ocorrência detalhada
                            descricao_util = ocorrencias_detalhadas[0]['descricao'] if ocorrencias_detalhadas else (desc_evento[0] if desc_evento else 'Erro desconhecido')
                            
                            return {
                                'sucesso': False,
                                'rejeitado': True,
                                'mensagem': f'Evento rejeitado pelo eSocial (Código {cd_evento[0]})',
                                'detalhes': descricao_util,
                                'ocorrencias': ocorrencias_detalhadas,
                                'resposta_completa': {
                                    'cd_resposta': cd_evento[0] if cd_evento else None,
                                    'desc_resposta': desc_evento[0] if desc_evento else None,
                                    'ocorrencias_detalhadas': ocorrencias_detalhadas
                                }
                            }
                    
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
                
                # Extrair recibo(s) do retorno
                recibos = xml_response.xpath('//*[local-name()="nrRecibo"]/text()')
                
                # Salvar arquivo de retorno
                s5501_path = self._salvar_retorno_s5501(
                    xml_original_path,
                    s5501_xml,
                    tipo_retorno=tipo_retorno
                )
                
                return {
                    'sucesso': True,
                    'mensagem': f'Retorno {tipo_retorno} baixado com sucesso',
                    'tipo_retorno': tipo_retorno,
                    's5501_path': s5501_path,
                    'protocolo': protocolo,
                    'recibos': recibos if recibos else None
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
    
    def _salvar_retorno_s5501(self, xml_original_path, s5501_xml, tipo_retorno='S5501'):
        """
        Salva arquivo de retorno S-5501/S-5503 no mesmo diretório do XML original
        
        Args:
            xml_original_path: caminho do XML enviado
            s5501_xml: XML do evento S-5501 ou S-5503
            tipo_retorno: 'S5501' (tributos S-2501) ou 'S5503' (FGTS S-2500)
            
        Returns:
            Caminho do arquivo salvo
        """
        try:
            dir_path = os.path.dirname(xml_original_path)
            base_name = os.path.basename(xml_original_path)
            
            nome_sem_ext = base_name.replace('.xml', '').replace('_ASSINADO', '')
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            s5501_nome = f"{nome_sem_ext}_RETORNO_{tipo_retorno}_{timestamp}.xml"
            
            s5501_path = os.path.join(dir_path, s5501_nome)
            
            with open(s5501_path, 'w', encoding='utf-8') as f:
                f.write(s5501_xml)
            
            return s5501_path
            
        except Exception as e:
            print(f"Erro ao salvar S-5501: {e}")
            return None

