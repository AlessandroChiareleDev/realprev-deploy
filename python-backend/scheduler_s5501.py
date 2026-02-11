"""
Scheduler automático para baixar retornos S-5501 pendentes
Executa em segundo plano a cada 15 minutos
"""

# CONTROLE DO SCHEDULER - Altere para False para pausar durante testes
SCHEDULER_ENABLED = True  # ✅ REATIVADO em 03/02/2026

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler
from database import SessionLocal
import models
from esocial.esocial_client import ESocialClient
from esocial.s5501_parser import S5501Parser
from esocial.certificate_manager import CertificateManager
from config import ESOCIAL_AMBIENTE, SCHEDULER_INTERVAL_MINUTES, SCHEDULER_ALERT_DAYS

# Configurar logging
logger = logging.getLogger('S5501Scheduler')
logger.setLevel(logging.INFO)

# Criar formatador
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Handler para arquivo com rotação automática
# Mantém 100KB por arquivo, máximo de 2 backups (total ~300KB)
file_handler = RotatingFileHandler(
    's5501_scheduler.log', 
    mode='a', 
    maxBytes=100*1024,  # 100KB
    backupCount=2,  # Mantém 2 backups
    encoding='utf-8'
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Handler para console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Adicionar handlers apenas se não existirem
if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

def salvar_resumo_log(timestamp, total_pendentes, processos_detalhes):
    """
    Salva um resumo estruturado da execução do scheduler
    Mantém apenas as últimas 50 execuções para evitar volume excessivo
    """
    import json
    import os
    
    log_resumo_path = 's5501_scheduler_resumo.json'
    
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
    
    resumos.insert(0, novo_resumo)  # Adicionar no início (mais recente primeiro)
    
    # Manter apenas últimas 50 execuções
    resumos = resumos[:50]
    
    # Salvar
    with open(log_resumo_path, 'w', encoding='utf-8') as f:
        json.dump(resumos, f, ensure_ascii=False, indent=2)

def verificar_e_baixar_s5501_pendentes():
    """
    Verifica registros com protocolo mas sem S-5501 processado
    e tenta baixar automaticamente
    """
    import json
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    logger.info(f"🔄 [{timestamp}] Iniciando verificação de S-5501 pendentes...")
    
    db = SessionLocal()
    try:
        # Buscar registros com protocolo mas sem retorno S-5501
        registros_pendentes = db.query(models.ReposWebService).filter(
            models.ReposWebService.protocolo.isnot(None),
            models.ReposWebService.protocolo != '',
            models.ReposWebService.status == 'S',  # Apenas enviados com sucesso
            ~models.ReposWebService.id.in_(
                db.query(models.RetornoS5501.repos_webservice_id)
            )
        ).all()
        
        if not registros_pendentes:
            logger.info(f"✅ [{timestamp}] Nenhum registro pendente encontrado")
            # Salvar resumo estruturado
            salvar_resumo_log(timestamp, 0, [])
            return
        
        logger.info(f"📋 [{timestamp}] Encontrados {len(registros_pendentes)} registro(s) pendente(s)")
        
        # Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            logger.error("❌ Nenhum certificado ativo encontrado")
            return
        
        # Descriptografar senha do certificado
        cert_manager = CertificateManager()
        try:
            senha_certificado = cert_manager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            logger.error(f"❌ Erro ao descriptografar senha do certificado: {e}")
            return
        
        # Processar cada registro pendente
        client = ESocialClient(ambiente=ESOCIAL_AMBIENTE)
        sucessos = 0
        erros = 0
        processando = 0
        processos_detalhes = []
        
        for record in registros_pendentes:
            logger.info(f"📄 Processando registro ID {record.id} - CPF: {record.cpfTrab} - Protocolo: {record.protocolo}")
            
            try:
                # Buscar empregador
                empregador = db.query(models.IdeEmpregador).join(
                    models.EvtContProc
                ).join(
                    models.IdeTrab
                ).filter(
                    models.IdeTrab.cpfTrab == record.cpfTrab,
                    models.EvtContProc.nrProcTrab == record.processo
                ).first()
                
                if not empregador:
                    logger.warning(f"⚠️  Empregador não encontrado para registro {record.id}")
                    processos_detalhes.append({
                        'id': record.id,
                        'cpf': record.cpfTrab,
                        'processo': record.processo,
                        'protocolo': record.protocolo,
                        'status': 'erro',
                        'mensagem': 'Empregador não encontrado'
                    })
                    erros += 1
                    continue
                
                # Construir path do XML
                import os
                # Manter pontos no processo, substituir apenas as barras
                processo_formatado = record.processo.replace('/', '-')
                xml_pattern = f"S2501_{record.cpfTrab}_{processo_formatado}"
                xml_files = [f for f in os.listdir('Repositorio_XML') if xml_pattern in f and '_ASSINADO.xml' in f]
                
                if not xml_files:
                    logger.warning(f"⚠️  XML original não encontrado para registro {record.id}")
                    xml_path = f"Repositorio_XML/S2501_{record.cpfTrab}_{processo_formatado}.xml"
                else:
                    # Pegar o arquivo mais recente (último na lista ordenada)
                    xml_files.sort()
                    xml_path = f"Repositorio_XML/{xml_files[-1]}"
                    logger.info(f"📄 XML encontrado: {xml_files[-1]}")
                
                # Construir caminho do certificado baseado no diretório do script
                import ntpath
                cert_filename = ntpath.basename(certificado.arquivo_path)
                cert_full_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
                
                # Consultar e baixar S-5501
                resultado = client.consultar_e_baixar_s5501(
                    protocolo=record.protocolo,
                    xml_original_path=xml_path,
                    cert_path=cert_full_path,
                    cert_password=senha_certificado,
                    tp_insc_empregador='1',
                    nr_insc_empregador=empregador.nrinsc
                )
                
                if not resultado['sucesso']:
                    # Verificar se foi rejeitado
                    if resultado.get('rejeitado'):
                        logger.error(f"❌ Registro {record.id}: REJEITADO pelo eSocial")
                        logger.error(f"   Motivo: {resultado.get('detalhes')}")
                        
                        # Formatar ocorrências para exibição
                        ocorrencias_texto = ""
                        if resultado.get('ocorrencias'):
                            ocorrencias_texto = "\n".join([
                                f"• Tipo {oc['tipo']} - Código {oc['codigo']}: {oc['descricao'][:200]}"
                                for oc in resultado['ocorrencias']
                            ])
                        
                        # Atualizar status para RJ (Rejeitado) e salvar detalhes
                        record.status = 'RJ'
                        mensagem_ocorr = f"❌ REJEITADO - {resultado.get('detalhes', 'Verifique portal eSocial')}"
                        if ocorrencias_texto:
                            mensagem_ocorr += f"\n\nOCORRÊNCIAS:\n{ocorrencias_texto}"
                        
                        # Limitar tamanho do campo para não exceder limite do banco
                        record.ocorr = mensagem_ocorr[:2000]
                        db.commit()
                        
                        processos_detalhes.append({
                            'id': record.id,
                            'cpf': record.cpfTrab,
                            'processo': record.processo,
                            'protocolo': record.protocolo,
                            'status': 'rejeitado',
                            'mensagem': resultado.get('detalhes'),
                            'ocorrencias': resultado.get('ocorrencias', []),
                            'resposta_esocial': resultado.get('resposta_completa')
                        })
                        erros += 1
                        continue
                    
                    if resultado.get('processando') == '201':
                        # Calcular tempo desde envio
                        tempo_espera = datetime.now() - record.dtenvio
                        dias = tempo_espera.days
                        horas = tempo_espera.seconds // 3600
                        
                        # Mensagem clara sobre o status
                        if dias == 0:
                            tempo_msg = f"{horas}h"
                        elif dias == 1:
                            tempo_msg = f"{dias} dia"
                        else:
                            tempo_msg = f"{dias} dias"
                        
                        mensagem_status = f"✅ Enviado com sucesso. eSocial processando há {tempo_msg}."
                        
                        # Adicionar avisos se houver
                        avisos_texto = ""
                        if resultado.get('avisos'):
                            avisos_texto = "\n⚠️ AVISOS:\n" + "\n".join([
                                f"• Código {av['codigo']}: {av['descricao'][:200]}"
                                for av in resultado['avisos']
                            ])
                        
                        # Alerta se passou muito tempo (configurável via config.py)
                        if dias >= SCHEDULER_ALERT_DAYS:
                            mensagem_status += " ⚠️ Verifique no portal eSocial se há pendências."
                            logger.warning(f"⚠️  Registro {record.id}: Aguardando S-5501 há {dias} dias - pode haver problema no eSocial")
                        
                        logger.info(f"⏳ Registro {record.id}: {mensagem_status}")
                        logger.info(f"   Resposta eSocial: {resultado.get('resposta_completa', {})}")
                        
                        # Atualizar mensagem no banco de dados para o frontend exibir
                        mensagem_banco = mensagem_status
                        if avisos_texto:
                            mensagem_banco += avisos_texto
                        
                        record.ocorr = mensagem_banco[:2000]  # Limitar tamanho
                        db.commit()
                        
                        processos_detalhes.append({
                            'id': record.id,
                            'cpf': record.cpfTrab,
                            'processo': record.processo,
                            'protocolo': record.protocolo,
                            'status': 'aguardando_s5501',
                            'mensagem': mensagem_status,
                            'dias_espera': dias,
                            'avisos': resultado.get('avisos', []),
                            'resposta_esocial': resultado.get('resposta_completa')
                        })
                        processando += 1
                    else:
                        mensagem = resultado.get('mensagem', resultado.get('erro'))
                        logger.warning(f"⚠️  Registro {record.id}: {mensagem}")
                        processos_detalhes.append({
                            'id': record.id,
                            'cpf': record.cpfTrab,
                            'processo': record.processo,
                            'protocolo': record.protocolo,
                            'status': 'erro',
                            'mensagem': mensagem
                        })
                        erros += 1
                    continue
                
                # S-5501 baixado! Processar e salvar
                s5501_path = resultado['s5501_path']
                
                with open(s5501_path, 'r', encoding='utf-8') as f:
                    xml_content = f.read()
                
                parser = S5501Parser(xml_content)
                dados = parser.parse()
                resumo = parser.get_resumo()
                
                # Verificar se já existe
                retorno_existente = db.query(models.RetornoS5501).filter(
                    models.RetornoS5501.repos_webservice_id == record.id
                ).first()
                
                if retorno_existente:
                    db.delete(retorno_existente)
                    db.commit()
                
                # Criar novo retorno
                novo_retorno = models.RetornoS5501(
                    repos_webservice_id=record.id,
                    nr_rec_arq_base=resumo['nr_rec_arq_base'],
                    tp_insc=dados['ide_empregador']['tp_insc'],
                    nr_insc=dados['ide_empregador']['nr_insc'],
                    nr_proc_trab=resumo['nr_proc_trab'],
                    per_apur=resumo['per_apur'],
                    total_periodos=resumo['total_periodos'],
                    total_contribuicoes=resumo['total_contribuicoes'],
                    total_irrf=resumo['total_irrf'],
                    valor_total_contrib=resumo['valor_total_contrib'],
                    valor_total_irrf=resumo['valor_total_irrf'],
                    valor_total_geral=resumo['valor_total_geral'],
                    xml_path=os.path.basename(s5501_path)
                )
                
                db.add(novo_retorno)
                db.flush()
                
                # Salvar tributos, contribuições e IRRF
                for trib in dados['tributos']:
                    tributo_db = models.RetornoS5501Tributo(
                        retorno_s5501_id=novo_retorno.id,
                        per_ref=trib['per_ref'],
                        vr_bc_cp_mensal=trib.get('vr_bc_cp_mensal'),
                        vr_bc_cp13=trib.get('vr_bc_cp13'),
                        vr_rend_trib=trib.get('vr_rend_trib'),
                        vr_rend_trib13=trib.get('vr_rend_trib13')
                    )
                    db.add(tributo_db)
                    db.flush()
                    
                    # Contribuições
                    for contrib in trib.get('contribuicoes', []):
                        contrib_db = models.RetornoS5501Contrib(
                            tributo_id=tributo_db.id,
                            tp_cr=contrib['tp_cr'],
                            vr_cr=contrib['vr_cr']
                        )
                        db.add(contrib_db)
                    
                    # IRRF
                    for irrf in trib.get('irrf', []):
                        irrf_db = models.RetornoS5501IRRF(
                            tributo_id=tributo_db.id,
                            tp_cr=irrf['tp_cr'],
                            vr_ir_ret=irrf['vr_ir_ret']
                        )
                        db.add(irrf_db)
                
                db.commit()
                
                # Atualizar status do registro para PS (Processado com Sucesso - S-5501 recebido)
                record.status = 'PS'
                record.ocorr = f"S-5501 processado com sucesso - Total: R$ {resumo['valor_total_geral']:.2f}"
                db.commit()
                
                logger.info(f"✅ Registro {record.id}: S-5501 baixado e processado com sucesso! "
                           f"Períodos: {resumo['total_periodos']}, "
                           f"Contribuições: {resumo['total_contribuicoes']}, "
                           f"Valor Total: R$ {resumo['valor_total_geral']:.2f}")
                processos_detalhes.append({
                    'id': record.id,
                    'cpf': record.cpfTrab,
                    'processo': record.processo,
                    'protocolo': record.protocolo,
                    'status': 'sucesso',
                    'mensagem': f"S-5501 baixado - R$ {resumo['valor_total_geral']:.2f}",
                    'periodos': resumo['total_periodos'],
                    'contribuicoes': resumo['total_contribuicoes'],
                    'valor_total': resumo['valor_total_geral']
                })
                sucessos += 1
                
            except Exception as e:
                logger.error(f"❌ Erro ao processar registro {record.id}: {str(e)}")
                processos_detalhes.append({
                    'id': record.id,
                    'cpf': record.cpfTrab,
                    'processo': record.processo,
                    'protocolo': record.protocolo,
                    'status': 'erro',
                    'mensagem': str(e)
                })
                erros += 1
                db.rollback()
        
        # Resumo detalhado
        if processando > 0:
            msg_aguardando = f"{processando} aguardando S-5501 (envio OK, eSocial processando)"
        else:
            msg_aguardando = "0 aguardando"
            
        logger.info(f"📊 [{timestamp}] Resumo: {sucessos} sucesso(s), {msg_aguardando}, {erros} erro(s)")
        
        # Salvar resumo estruturado
        salvar_resumo_log(timestamp, len(registros_pendentes), processos_detalhes)
        
    except Exception as e:
        logger.error(f"❌ Erro geral no scheduler: {str(e)}")
    finally:
        db.close()

# Criar scheduler global
scheduler = None

def iniciar_scheduler():
    """Inicia o scheduler em segundo plano"""
    global scheduler
    
    # Verificar se está habilitado
    if not SCHEDULER_ENABLED:
        logger.warning("⚠️  Scheduler S-5501 DESABILITADO (SCHEDULER_ENABLED = False)")
        return
    
    if scheduler is not None:
        logger.warning("⚠️  Scheduler já está rodando")
        return
    
    scheduler = BackgroundScheduler()
    
    # Agendar job (intervalo configurável via config.py)
    scheduler.add_job(
        verificar_e_baixar_s5501_pendentes,
        'interval',
        minutes=SCHEDULER_INTERVAL_MINUTES,
        id='s5501_job',
        name='Verificar S-5501 pendentes',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info(f"🚀 Scheduler iniciado! Verificando S-5501 pendentes a cada {SCHEDULER_INTERVAL_MINUTES} minutos")
    
    # Executar imediatamente na primeira vez
    logger.info("🔄 Executando primeira verificação...")
    verificar_e_baixar_s5501_pendentes()

def parar_scheduler():
    """Para o scheduler"""
    global scheduler
    
    if scheduler is not None:
        scheduler.shutdown()
        scheduler = None
        logger.info("🛑 Scheduler parado")

def status_scheduler():
    """Retorna status do scheduler"""
    if scheduler is None:
        return {"rodando": False, "mensagem": "Scheduler não iniciado"}
    
    jobs = scheduler.get_jobs()
    if not jobs:
        return {"rodando": False, "mensagem": "Nenhum job agendado"}
    
    job = jobs[0]
    return {
        "rodando": True,
        "nome": job.name,
        "proxima_execucao": job.next_run_time.strftime('%d/%m/%Y %H:%M:%S') if job.next_run_time else "N/A",
        "intervalo": f"{SCHEDULER_INTERVAL_MINUTES} minutos"
    }
