"""
Serviço de Scraping do e-CAC para extrair procurações
Data: 01/02/2026
Autor: Sistema eSocial S-2500/S-2501
"""
import requests
from bs4 import BeautifulSoup
import re
import logging
from typing import List, Dict
import tempfile
import os
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.backends import default_backend

logger = logging.getLogger(__name__)

class EcacScraperService:
    """Extrai procurações do portal e-CAC da Receita Federal"""
    
    # URLs corretas da Receita Federal
    RFB_BASE = "https://servicos.receitafederal.gov.br"
    RFB_LOGIN = "https://servicos.receitafederal.gov.br/servico/autenticacao/certificado"
    RFB_AUTORIZACOES = "https://servicos.receitafederal.gov.br/servico/autorizacoes/minhas-autorizacoes"
    
    # Headers simulando navegador Chrome
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0'
    }
    
    @staticmethod
    def _convert_pfx_to_pem(pfx_path: str, password: str) -> tuple:
        """Converte .pfx para PEM (certificado + chave)"""
        try:
            with open(pfx_path, 'rb') as f:
                pfx_data = f.read()
            
            private_key, certificate, _ = pkcs12.load_key_and_certificates(
                pfx_data,
                password.encode(),
                backend=default_backend()
            )
            
            # Arquivos temporários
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
            logger.error(f"Erro ao converter .pfx: {e}", exc_info=True)
            raise
    
    @staticmethod
    def extrair_procuracoes_ecac(cert_path: str, cert_password: str) -> Dict:
        """
        Extrai lista de CNPJs/CPFs que o titular pode representar
        
        Args:
            cert_path: Caminho do certificado .pfx
            cert_password: Senha do certificado
            
        Returns:
            {
                'sucesso': bool,
                'procuracoes': [
                    {
                        'cnpj_cpf': str,
                        'tipo': 'PF' ou 'PJ',
                        'perfil': str (descrição)
                    }
                ],
                'erro': str (se houver)
            }
        """
        
        cert_pem_path = None
        key_pem_path = None
        session = None
        
        try:
            logger.info("=== INÍCIO SCRAPING e-CAC ===")
            logger.info(f"Certificado: {cert_path}")
            
            logger.info("Convertendo certificado para PEM...")
            cert_pem_path, key_pem_path = EcacScraperService._convert_pfx_to_pem(
                cert_path, cert_password
            )
            logger.info(f"✅ Certificado convertido: cert={cert_pem_path}, key={key_pem_path}")
            
            # Criar sessão com certificado
            session = requests.Session()
            session.cert = (cert_pem_path, key_pem_path)
            session.verify = True
            session.headers.update(EcacScraperService.HEADERS)
            
            logger.info(f"Acessando página de autorizações: {EcacScraperService.RFB_AUTORIZACOES}")
            
            # 1. Fazer login com certificado e acessar página de autorizações
            response_autorizacoes = session.get(
                EcacScraperService.RFB_AUTORIZACOES,
                timeout=45,
                allow_redirects=True
            )
            
            logger.info(f"Autorizações: HTTP {response_autorizacoes.status_code}")
            logger.info(f"URL final: {response_autorizacoes.url}")
            logger.info(f"Tamanho HTML: {len(response_autorizacoes.text)} chars")
            
            if response_autorizacoes.status_code != 200:
                return {
                    'sucesso': False,
                    'erro': f'Erro ao acessar autorizações: HTTP {response_autorizacoes.status_code}',
                    'url_tentada': EcacScraperService.RFB_AUTORIZACOES,
                    'url_real': response_autorizacoes.url,
                    'html_snippet': response_autorizacoes.text[:1000]
                }
            
            # Parse do HTML
            logger.info("Fazendo parse do HTML...")
            soup = BeautifulSoup(response_autorizacoes.text, 'html.parser')
            
            procuracoes = []
            
            # Debug: Verificar título da página
            title = soup.find('title')
            logger.info(f"Título da página: {title.text if title else 'N/A'}")
            
            # Buscar CNPJs/CPFs nos inputs, botões ou divs
            logger.info("Buscando inputs com CNPJs/CPFs...")
            inputs = soup.find_all('input', {'type': ['text', 'radio', 'button']})
            logger.info(f"Encontrados {len(inputs)} inputs")
            for input_tag in inputs:
                value = input_tag.get('value', '')
                # Verificar se é CNPJ (14 dígitos) ou CPF (11 dígitos)
                numeros = re.sub(r'\D', '', value)
                
                if len(numeros) == 14:  # CNPJ
                    procuracoes.append({
                        'cnpj_cpf': numeros,
                        'tipo': 'PJ',
                        'perfil': 'Procurador de pessoa jurídica - CNPJ'
                    })
                elif len(numeros) == 11:  # CPF
                    procuracoes.append({
                        'cnpj_cpf': numeros,
                        'tipo': 'PF',
                        'perfil': 'Procurador de pessoa física - CPF'
                    })
            
            # Padrão 2: Buscar no texto completo da página
            logger.info("Buscando CNPJs/CPFs no texto da página...")
            all_text = soup.get_text()
            cnpjs_found = re.findall(r'\b\d{14}\b', all_text)
            cpfs_found = re.findall(r'\b\d{11}\b', all_text)
            
            logger.info(f"CNPJs encontrados (regex): {cnpjs_found}")
            logger.info(f"CPFs encontrados (regex): {cpfs_found}")
            
            for cnpj in cnpjs_found:
                if not any(p['cnpj_cpf'] == cnpj for p in procuracoes):
                    procuracoes.append({
                        'cnpj_cpf': cnpj,
                        'tipo': 'PJ',
                        'perfil': 'Procurador de pessoa jurídica - CNPJ'
                    })
            
            for cpf in cpfs_found:
                if not any(p['cnpj_cpf'] == cpf for p in procuracoes):
                    procuracoes.append({
                        'cnpj_cpf': cpf,
                        'tipo': 'PF',
                        'perfil': 'Procurador de pessoa física - CPF'
                    })
            
            # Remover duplicatas
            seen = set()
            procuracoes_unicas = []
            for proc in procuracoes:
                if proc['cnpj_cpf'] not in seen:
                    seen.add(proc['cnpj_cpf'])
                    procuracoes_unicas.append(proc)
            
            logger.info(f"Total de procurações encontradas: {len(procuracoes_unicas)}")
            logger.info("=== FIM SCRAPING e-CAC ===")
            
            return {
                'sucesso': True,
                'procuracoes': procuracoes_unicas,
                'html_debug': response_perfis.text if len(procuracoes_unicas) == 0 else None,
                'html_snippet': response_perfis.text[:1000] if len(procuracoes_unicas) == 0 else None
            }
            
        except requests.exceptions.SSLError as e:
            logger.error(f"Erro SSL: {e}", exc_info=True)
            return {
                'sucesso': False,
                'erro': f'Erro SSL ao conectar com e-CAC: {str(e)}'
            }
        except requests.exceptions.Timeout:
            return {
                'sucesso': False,
                'erro': 'Timeout na conexão com e-CAC'
            }
        except Exception as e:
            logger.error(f"Erro ao extrair procurações: {e}", exc_info=True)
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
    def sincronizar_procuracoes_banco(
        certificado_id: int,
        cpf_titular: str,
        cert_path: str,
        cert_password: str,
        db_session,
        ambiente: str = 'producao-restrita'
    ) -> Dict:
        """
        Extrai procurações do e-CAC e salva no banco
        
        Returns:
            {
                'sucesso': bool,
                'total_procuracoes': int,
                'novas': int,
                'atualizadas': int
            }
        """
        from models import ProcuracaoEletronica
        from datetime import datetime
        import json
        
        # Extrair do e-CAC
        resultado = EcacScraperService.extrair_procuracoes_ecac(cert_path, cert_password)
        
        if not resultado['sucesso']:
            return resultado
        
        procuracoes_ecac = resultado['procuracoes']
        
        if not procuracoes_ecac:
            return {
                'sucesso': True,
                'total_procuracoes': 0,
                'novas': 0,
                'atualizadas': 0,
                'mensagem': 'Nenhuma procuração encontrada no e-CAC',
                'html_debug': resultado.get('html_debug')
            }
        
        novas = 0
        atualizadas = 0
        
        for proc_data in procuracoes_ecac:
            try:
                # Verificar se já existe
                proc_existente = db_session.query(ProcuracaoEletronica).filter_by(
                    certificado_id=certificado_id,
                    cnpj_cpf_outorgante=proc_data['cnpj_cpf']
                ).first()
                
                # Eventos padrão (todos)
                eventos_json = json.dumps(["S-1000", "S-1200", "S-2200", "S-2500", "S-2501", "S-5501"])
                
                if proc_existente:
                    # Atualizar
                    proc_existente.tipo_outorgante = proc_data['tipo']
                    proc_existente.tipos_eventos_autorizados = eventos_json
                    proc_existente.status = 'ativa'
                    proc_existente.validada_em = datetime.now()
                    atualizadas += 1
                else:
                    # Criar nova
                    nova_proc = ProcuracaoEletronica(
                        certificado_id=certificado_id,
                        cnpj_cpf_outorgante=proc_data['cnpj_cpf'],
                        nome_outorgante=f"Procuração {proc_data['tipo']} - {proc_data['cnpj_cpf']}",
                        tipo_outorgante=proc_data['tipo'],
                        tipos_eventos_autorizados=eventos_json,
                        nivel_acesso=proc_data['perfil'],
                        status='ativa',
                        validada_em=datetime.now()
                    )
                    db_session.add(nova_proc)
                    novas += 1
                
            except Exception as e:
                logger.error(f"Erro ao salvar procuração {proc_data.get('cnpj_cpf')}: {e}")
                continue
        
        db_session.commit()
        
        return {
            'sucesso': True,
            'total_procuracoes': len(procuracoes_ecac),
            'novas': novas,
            'atualizadas': atualizadas
        }
