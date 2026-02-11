"""
Scheduler automático para consultar retornos S-2500 pendentes
Executa em segundo plano a cada 15 minutos
Consulta eventos com protocolo mas sem resposta final do eSocial
"""

# CONTROLE DO SCHEDULER - Altere para False para pausar durante testes
SCHEDULER_ENABLED = True  # ✅ REATIVADO em 03/02/2026

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import logging
from logging.handlers import RotatingFileHandler
import json
import os
from mongodb_config import get_database
from esocial.esocial_client import ESocialClient
from esocial.certificate_manager import CertificateManager
from config import ESOCIAL_AMBIENTE, SCHEDULER_INTERVAL_MINUTES
from database import SessionLocal
import models

# Configurar logging
logger = logging.getLogger('S2500Scheduler')
logger.setLevel(logging.INFO)

# Criar formatador
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Handler para arquivo com rotação automática
file_handler = RotatingFileHandler(
    's2500_scheduler.log', 
    mode='a', 
    maxBytes=100*1024,  # 100KB
    backupCount=2,
    encoding='utf-8'
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Handler para console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Adicionar handlers
if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

# Scheduler global
scheduler = None
execucoes = []  # Histórico de execuções

def salvar_resumo_log(timestamp, total_pendentes, processos_detalhes):
    """
    Salva um resumo estruturado da execução do scheduler
    Mantém apenas as últimas 50 execuções
    """
    log_resumo_path = 's2500_scheduler_resumo.json'
    
    # Carregar resumos existentes
    if os.path.exists(log_resumo_path):
        with open(log_resumo_path, 'r', encoding='utf-8') as f:
            try:
                resumos = json.load(f)
            except:
                resumos = []
    else:
        resumos = []
    
    # Adicionar novo resumo
    novo_resumo = {
        'timestamp': timestamp,
        'total_pendentes': total_pendentes,
        'processos': processos_detalhes
    }
    
    resumos.insert(0, novo_resumo)
    resumos = resumos[:50]  # Manter últimas 50 execuções
    
    with open(log_resumo_path, 'w', encoding='utf-8') as f:
        json.dump(resumos, f, ensure_ascii=False, indent=2)

def consultar_retorno_s2500(draft_id: str, protocolo: str, ambiente: str, certificado_pfx: bytes, senha_cert: str):
    """
    Consulta o retorno de um evento S-2500 específico no eSocial (VERSÃO SÍNCRONA)
    """
    try:
        client = ESocialClient(ambiente=ambiente)
        
        # Preparar XML de consulta
        xml_consulta = f"""<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/consulta/retornoEvento/v1_0_0">
    <consultaLoteEventos>
        <protocoloEnvio>{protocolo}</protocoloEnvio>
    </consultaLoteEventos>
</eSocial>"""
        
        # Enviar consulta
        response = client.consultar_lote_eventos(
            xml_consulta=xml_consulta,
            certificado_pfx=certificado_pfx,
            senha_certificado=senha_cert
        )
        
        # Processar resposta
        if response.get('status') == 'processed':
            return {
                'status': 'processed',
                'recibo': response.get('recibos', [None])[0],
                'data_processamento': datetime.now().isoformat()
            }
        elif response.get('status') == 'rejected':
            return {
                'status': 'rejected',
                'ocorrencias': response.get('ocorrencias', []),
                'data_processamento': datetime.now().isoformat()
            }
        else:
            return {
                'status': 'pending',
                'descricao': response.get('descricao', 'Aguardando processamento')
            }
            
    except Exception as e:
        logger.error(f"❌ Erro ao consultar draft {draft_id}: {e}")
        return {
            'status': 'error',
            'erro': str(e)
        }

def verificar_e_consultar_s2500_pendentes():
    """
    Verifica drafts S-2500 com protocolo mas sem retorno final
    e consulta automaticamente no eSocial (VERSÃO SÍNCRONA)
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    logger.info(f"🔄 [{timestamp}] Iniciando verificação de S-2500 pendentes...")
    
    # Conectar ao MongoDB
    db = get_database()
    collection = db['esocial_events']
    
    # Buscar certificado ativo no SQLite
    sql_db = SessionLocal()
    try:
        certificado = sql_db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            logger.error("❌ Nenhum certificado ativo encontrado")
            salvar_resumo_log(timestamp, 0, [])
            return
        
        # Descriptografar senha e ler certificado do disco
        cert_manager = CertificateManager()
        try:
            senha_cert = cert_manager.decrypt_password(certificado.senha_encrypted)
            
            # Construir caminho do certificado baseado no diretório do script
            # O arquivo_path contém o nome do arquivo, não o caminho completo
            import ntpath
            cert_filename = ntpath.basename(certificado.arquivo_path)
            cert_full_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
            
            # Ler arquivo .pfx do disco
            with open(cert_full_path, 'rb') as f:
                certificado_pfx = f.read()
                
        except FileNotFoundError:
            logger.error(f"❌ Arquivo de certificado não encontrado: {cert_full_path}")
            return
        except Exception as e:
            logger.error(f"❌ Erro ao processar certificado: {e}")
            return
            
    finally:
        sql_db.close()
    
    # Buscar eventos S-2500 pendentes
    cinco_minutos_atras = datetime.now() - timedelta(minutes=5)
    
    pendentes = list(collection.find({
        'protocolo': {'$exists': True, '$ne': None, '$ne': ''},
        'status': {'$in': ['sent', 'PENDENTE/ENVIADO', 'S']},
        'created_at': {'$lt': cinco_minutos_atras}
    }))
    
    if not pendentes:
        logger.info(f"✅ [{timestamp}] Nenhum S-2500 pendente encontrado")
        salvar_resumo_log(timestamp, 0, [])
        return
    
    logger.info(f"📋 [{timestamp}] Encontrados {len(pendentes)} evento(s) S-2500 pendente(s)")
    
    # Processar cada evento pendente
    sucessos = 0
    erros = 0
    ainda_processando = 0
    processos_detalhes = []
    
    for draft in pendentes:
        draft_id = str(draft['_id'])
        protocolo = draft.get('protocolo', '')
        cpf_trab = draft.get('formData', {}).get('ideTrab', {}).get('cpfTrab', 'N/A')
        nr_proc = draft.get('formData', {}).get('infoProcesso', {}).get('nrProcTrab', 'N/A')
        
        logger.info(f"📄 Consultando draft {draft_id} - CPF: {cpf_trab} - Processo: {nr_proc} - Protocolo: {protocolo}")
        
        try:
            # Consultar retorno
            resultado = consultar_retorno_s2500(
                draft_id=draft_id,
                protocolo=protocolo,
                ambiente=ESOCIAL_AMBIENTE,
                certificado_pfx=certificado_pfx,
                senha_cert=senha_cert
            )
            
            # Atualizar MongoDB conforme resultado
            if resultado['status'] == 'processed':
                collection.update_one(
                    {'_id': draft['_id']},
                    {
                        '$set': {
                            'status': 'processed',
                            'recibo': resultado.get('recibo'),
                            'data_processamento': resultado.get('data_processamento'),
                            'updated_at': datetime.now()
                        }
                    }
                )
                sucessos += 1
                processos_detalhes.append({
                    'draft_id': draft_id,
                    'cpf': cpf_trab,
                    'processo': nr_proc,
                    'resultado': 'PROCESSADO ✅',
                    'recibo': resultado.get('recibo', 'N/A')
                })
                logger.info(f"✅ Draft {draft_id} processado com sucesso! Recibo: {resultado.get('recibo')}")
                
            elif resultado['status'] == 'rejected':
                ocorrencias = resultado.get('ocorrencias', [])
                collection.update_one(
                    {'_id': draft['_id']},
                    {
                        '$set': {
                            'status': 'REJEITADO',
                            'ocorrencias': ocorrencias,
                            'data_processamento': resultado.get('data_processamento'),
                            'updated_at': datetime.now()
                        }
                    }
                )
                erros += 1
                processos_detalhes.append({
                    'draft_id': draft_id,
                    'cpf': cpf_trab,
                    'processo': nr_proc,
                    'resultado': 'REJEITADO ❌',
                    'erros': len(ocorrencias)
                })
                logger.warning(f"❌ Draft {draft_id} REJEITADO! {len(ocorrencias)} erro(s)")
                
            elif resultado['status'] == 'pending':
                ainda_processando += 1
                processos_detalhes.append({
                    'draft_id': draft_id,
                    'cpf': cpf_trab,
                    'processo': nr_proc,
                    'resultado': 'AGUARDANDO ⏳'
                })
                logger.info(f"⏳ Draft {draft_id} ainda processando...")
                
            else:  # error
                erros += 1
                logger.error(f"❌ Erro ao consultar draft {draft_id}: {resultado.get('erro')}")
                
        except Exception as e:
            erros += 1
            logger.error(f"❌ Exceção ao processar draft {draft_id}: {e}")
    
    # Resumo final
    logger.info(f"📊 [{timestamp}] Resumo: {sucessos} processados, {erros} erros, {ainda_processando} aguardando")
    salvar_resumo_log(timestamp, len(pendentes), processos_detalhes)

def job_wrapper():
    """Wrapper para executar verificação síncrona"""
    try:
        verificar_e_consultar_s2500_pendentes()
    except Exception as e:
        logger.error(f"❌ Erro no scheduler S-2500: {e}")

def iniciar_scheduler():
    """Inicia o scheduler em background"""
    global scheduler
    
    # Verificar se está habilitado
    if not SCHEDULER_ENABLED:
        logger.warning("⚠️  Scheduler S-2500 DESABILITADO (SCHEDULER_ENABLED = False)")
        return
    
    if scheduler is not None and scheduler.running:
        logger.warning("⚠️  Scheduler S-2500 já está rodando")
        return
    
    scheduler = BackgroundScheduler()
    
    # Agendar verificação a cada X minutos
    scheduler.add_job(
        job_wrapper,
        'interval',
        minutes=SCHEDULER_INTERVAL_MINUTES,
        id='verificar_s2500_pendentes',
        name='Verificar S-2500 pendentes',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info(f"🚀 Scheduler S-2500 iniciado! Verificando a cada {SCHEDULER_INTERVAL_MINUTES} minutos")
    
    # Executar primeira verificação imediatamente
    logger.info("🔄 Executando primeira verificação...")
    job_wrapper()

def parar_scheduler():
    """Para o scheduler"""
    global scheduler
    
    if scheduler is not None and scheduler.running:
        scheduler.shutdown()
        logger.info("🛑 Scheduler S-2500 parado")
    else:
        logger.warning("⚠️  Scheduler S-2500 não estava rodando")

def status_scheduler():
    """Retorna o status atual do scheduler - compatível com S-5501"""
    global scheduler
    
    if scheduler is None:
        return {
            "rodando": False,
            "mensagem": "Scheduler não iniciado"
        }
    
    jobs = scheduler.get_jobs()
    if not jobs:
        return {
            "rodando": False,
            "mensagem": "Nenhum job agendado"
        }
    
    job = jobs[0]
    return {
        "rodando": True,
        "nome": job.name,
        "proxima_execucao": job.next_run_time.strftime('%d/%m/%Y %H:%M:%S') if job.next_run_time else "N/A",
        "intervalo": f"{SCHEDULER_INTERVAL_MINUTES} minutos"
    }

def obter_logs():
    """Retorna os logs estruturados das últimas execuções"""
    log_resumo_path = 's2500_scheduler_resumo.json'
    
    if not os.path.exists(log_resumo_path):
        return []
    
    with open(log_resumo_path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except:
            return []
