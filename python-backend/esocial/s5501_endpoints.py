"""
Endpoints para processamento de retorno S-5501
Adicionar ao main.py

NOTA: Este arquivo define endpoints que dependem de get_current_user do main.py
Para usar estes endpoints, é necessário registrá-los no main.py após a definição de get_current_user
"""

from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
import models
from database import get_db
from esocial.s5501_parser import S5501Parser
import os
import glob
from datetime import datetime
import logging

# get_current_user será importado quando este módulo for registrado no main.py
# Declaração para type checking - ignora o erro do Pylance
def get_current_user(*args, **kwargs):  # type: ignore
    """Placeholder - será substituído pela função real do main.py"""
    raise NotImplementedError("Registre este módulo no main.py após definir get_current_user")


async def processar_retorno_s5501_endpoint(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Processa arquivo de retorno S-5501 e salva no banco
    
    Args:
        record_id: ID do registro ReposWebService que originou o retorno
    """
    try:
        # Buscar registro original
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        # Procurar arquivo de retorno S-5501
        xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
        base_name = record.xml_path.replace('.xml', '').replace('_ASSINADO', '')
        
        # Padrão: S2501_..._RETORNO_S5501_*.xml
        retorno_pattern = os.path.join(xml_dir, f"{base_name}_RETORNO_S5501_*.xml")
        retorno_files = glob.glob(retorno_pattern)
        
        if not retorno_files:
            raise HTTPException(
                status_code=404,
                detail="Arquivo de retorno S-5501 não encontrado. Verifique se o XML foi processado pelo eSocial."
            )
        
        # Pegar arquivo mais recente
        retorno_file = max(retorno_files, key=os.path.getctime)
        
        # Ler e parsear XML
        with open(retorno_file, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        parser = S5501Parser(xml_content)
        dados = parser.parse()
        resumo = parser.get_resumo()
        
        # Verificar se já existe retorno processado para este registro
        retorno_existente = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if retorno_existente:
            # Deletar retorno existente (cascade deleta os relacionamentos)
            db.delete(retorno_existente)
            db.commit()
        
        # Criar novo retorno
        novo_retorno = models.RetornoS5501(
            repos_webservice_id=record_id,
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
            xml_path=os.path.basename(retorno_file),
            dt_processamento=datetime.now()
        )
        
        db.add(novo_retorno)
        db.flush()  # Para obter o ID
        
        # Salvar tributos por período
        for info_trib in dados['ide_proc']['info_tributos']:
            tributo = models.RetornoS5501Tributo(
                retorno_s5501_id=novo_retorno.id,
                per_ref=info_trib['per_ref']
            )
            db.add(tributo)
            db.flush()
            
            # Salvar contribuições
            for contrib in info_trib['info_cr_contrib']:
                db_contrib = models.RetornoS5501Contrib(
                    tributo_id=tributo.id,
                    tp_cr=contrib['tp_cr'],
                    vr_cr=float(contrib['vr_cr'])
                )
                db.add(db_contrib)
            
            # Salvar IRRF
            for irrf in info_trib['info_cr_irrf']:
                db_irrf = models.RetornoS5501IRRF(
                    tributo_id=tributo.id,
                    tp_cr=irrf['tp_cr'],
                    vr_cr=float(irrf['vr_cr'])
                )
                db.add(db_irrf)
        
        db.commit()
        db.refresh(novo_retorno)
        
        return {
            "success": True,
            "message": "Retorno S-5501 processado com sucesso",
            "retorno_id": novo_retorno.id,
            "arquivo": os.path.basename(retorno_file),
            "resumo": resumo
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao processar retorno S-5501: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


async def visualizar_retorno_s5501_endpoint(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Visualiza retorno S-5501 processado
    
    Args:
        record_id: ID do registro ReposWebService
    """
    try:
        # Buscar retorno processado
        retorno = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if not retorno:
            raise HTTPException(
                status_code=404,
                detail="Retorno S-5501 não encontrado. Execute o processamento primeiro."
            )
        
        # Buscar tributos com contribuições e IRRF
        tributos_detalhados = []
        for tributo in retorno.tributos:
            tributos_detalhados.append({
                'per_ref': tributo.per_ref,
                'contribuicoes': [
                    {
                        'tp_cr': c.tp_cr,
                        'vr_cr': float(c.vr_cr)
                    } for c in tributo.contribuicoes
                ],
                'irrf': [
                    {
                        'tp_cr': i.tp_cr,
                        'vr_cr': float(i.vr_cr)
                    } for i in tributo.irrf
                ]
            })
        
        return {
            "success": True,
            "retorno": {
                "id": retorno.id,
                "nr_rec_arq_base": retorno.nr_rec_arq_base,
                "nr_proc_trab": retorno.nr_proc_trab,
                "per_apur": retorno.per_apur,
                "total_periodos": retorno.total_periodos,
                "total_contribuicoes": retorno.total_contribuicoes,
                "total_irrf": retorno.total_irrf,
                "valor_total_contrib": float(retorno.valor_total_contrib),
                "valor_total_irrf": float(retorno.valor_total_irrf),
                "valor_total_geral": float(retorno.valor_total_geral),
                "dt_processamento": retorno.dt_processamento.strftime('%d/%m/%Y %H:%M'),
                "tributos": tributos_detalhados
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao visualizar retorno S-5501: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def download_retorno_s5501_xml_endpoint(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Download do XML do retorno S-5501
    
    Args:
        record_id: ID do registro ReposWebService
    """
    try:
        # Buscar retorno
        retorno = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if not retorno:
            raise HTTPException(status_code=404, detail="Retorno S-5501 não encontrado")
        
        xml_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            retorno.xml_path
        )
        
        if not os.path.exists(xml_path):
            raise HTTPException(status_code=404, detail="Arquivo XML não encontrado")
        
        with open(xml_path, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        from fastapi.responses import Response
        return Response(
            content=xml_content,
            media_type="application/xml",
            headers={
                "Content-Disposition": f"attachment; filename={retorno.xml_path}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao fazer download do retorno S-5501: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
