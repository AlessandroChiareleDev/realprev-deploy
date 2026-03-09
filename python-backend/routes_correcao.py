"""
Rotas da API para Correção Monetária (SELIC + Multa)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal
from datetime import datetime, date

from database import get_db
from services.correcao_service import CorrecaoService
from schemas_correcao import (
    LancManuCorrecCreate,
    LancManuCorrecResponse,
    CorrecaoCalculoRequest,
    CorrecaoCalculoResponse,
    ResumoCorrecoesProcesso,
    CalcAuto100CorrecCreate,
    CalcAuto100CorrecResponse,
    CalcAutoParcCorrecCreate,
    CalcAutoParcCorrecResponse
)

router = APIRouter(prefix="/api/correcoes", tags=["Correção Monetária"])


@router.post("/manual/calcular", response_model=CorrecaoCalculoResponse)
def calcular_correcao_simples(
    request: CorrecaoCalculoRequest,
    db: Session = Depends(get_db)
):
    """
    Calcula correção monetária (SELIC + Multa) sem salvar no banco
    
    Útil para preview/simulação antes de salvar
    """
    from calculo_correcao import calcular_dctfweb
    
    try:
        # Converter strings para date
        if '/' in request.data_competencia:
            mes, ano = request.data_competencia.split('/')
            data_comp = date(int(ano), int(mes), 1)
        else:
            data_comp = datetime.fromisoformat(request.data_competencia).date()
        
        if '/' in request.data_pagamento:
            mes, ano = request.data_pagamento.split('/')
            data_pgt = date(int(ano), int(mes), 20)
        else:
            data_pgt = datetime.fromisoformat(request.data_pagamento).date()
        
        # Calcular
        resultado = calcular_dctfweb(
            valor_principal=Decimal(str(request.valor_principal)),
            data_competencia=data_comp,
            data_pagamento=data_pgt,
            session=db,
            aplicar_multa=request.aplicar_multa
        )
        
        # Converter para response
        return CorrecaoCalculoResponse(
            principal=float(resultado['principal']),
            juros=float(resultado['juros']),
            multa=float(resultado['multa']),
            total=float(resultado['total']),
            percentual_selic=resultado['percentual_selic'],
            dias_atraso=resultado['dias_atraso'],
            multa_percentual=resultado['multa_percentual'],
            vencimento_original=resultado['vencimento_original'].isoformat(),
            data_competencia=data_comp.isoformat(),
            data_pagamento=data_pgt.isoformat()
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao calcular correção: {str(e)}"
        )


@router.post("/manual", response_model=LancManuCorrecResponse, status_code=status.HTTP_201_CREATED)
def salvar_correcao_lancamento_manual(
    request: LancManuCorrecCreate,
    db: Session = Depends(get_db)
):
    """
    Calcula e salva correção para lançamento manual
    
    Se já existir correção para este calc_trib_id, retorna a existente
    """
    service = CorrecaoService(db)
    
    try:
        correcao = service.salvar_correcao_lancamento_manual(
            calc_trib_id=request.calc_trib_id,
            info_cr_contrib_id=request.info_cr_contrib_id,
            evt_cont_proc_id=request.evt_cont_proc_id,
            aplicar_multa=request.aplicar_multa,
            forcar_recalculo=False
        )
        
        return correcao
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao salvar correção: {str(e)}"
        )


@router.get("/manual/{calc_trib_id}", response_model=LancManuCorrecResponse)
def buscar_correcao_lancamento_manual(
    calc_trib_id: int,
    db: Session = Depends(get_db)
):
    """
    Busca correção existente por CalcTrib ID
    """
    service = CorrecaoService(db)
    correcao = service.buscar_correcao_lancamento_manual(calc_trib_id)
    
    if not correcao:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Correção não encontrada para CalcTrib {calc_trib_id}"
        )
    
    return correcao


@router.get("/processo/{evt_cont_proc_id}", response_model=List[LancManuCorrecResponse])
def listar_correcoes_processo(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Lista todas as correções de um processo
    """
    service = CorrecaoService(db)
    return service.listar_correcoes_por_processo(evt_cont_proc_id)


@router.get("/processo/{evt_cont_proc_id}/resumo", response_model=ResumoCorrecoesProcesso)
def resumo_correcoes_processo(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Retorna resumo/totalização das correções de um processo
    """
    service = CorrecaoService(db)
    resumo = service.obter_resumo_correcoes_processo(evt_cont_proc_id)
    
    return ResumoCorrecoesProcesso(
        quantidade=resumo['quantidade'],
        total_principal=float(resumo['total_principal']),
        total_juros=float(resumo['total_juros']),
        total_multa=float(resumo['total_multa']),
        total_geral=float(resumo['total_geral']),
        percentual_medio_selic=resumo['percentual_medio_selic'],
        dias_medio_atraso=resumo['dias_medio_atraso']
    )


@router.put("/manual/{calc_trib_id}/recalcular", response_model=LancManuCorrecResponse)
def recalcular_correcao(
    calc_trib_id: int,
    aplicar_multa: bool = False,
    db: Session = Depends(get_db)
):
    """
    Força recálculo de uma correção existente
    
    Útil quando a data de pagamento é alterada
    """
    service = CorrecaoService(db)
    
    # Buscar correção existente para pegar IDs relacionados
    correcao_existente = service.buscar_correcao_lancamento_manual(calc_trib_id)
    
    if not correcao_existente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Correção não encontrada para CalcTrib {calc_trib_id}"
        )
    
    try:
        correcao = service.salvar_correcao_lancamento_manual(
            calc_trib_id=calc_trib_id,
            info_cr_contrib_id=correcao_existente.info_cr_contrib_id,
            evt_cont_proc_id=correcao_existente.evt_cont_proc_id,
            aplicar_multa=aplicar_multa,
            forcar_recalculo=True
        )
        
        return correcao
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao recalcular correção: {str(e)}"
        )


@router.delete("/processo/{evt_cont_proc_id}")
def excluir_correcoes_processo(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Exclui todas as correções de um processo
    
    Chamado automaticamente quando processo é excluído
    """
    service = CorrecaoService(db)
    
    try:
        qtd = service.excluir_correcoes_processo(evt_cont_proc_id)
        
        return {
            "message": f"{qtd} correção(ões) excluída(s) com sucesso",
            "quantidade": qtd
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao excluir correções: {str(e)}"
        )


@router.put("/processo/{evt_cont_proc_id}/recalcular-todas")
def recalcular_todas_correcoes_processo(
    evt_cont_proc_id: int,
    aplicar_multa: bool = False,
    db: Session = Depends(get_db)
):
    """
    Recalcula todas as correções de um processo
    
    Útil quando a data de pagamento do processo é alterada
    """
    service = CorrecaoService(db)
    
    try:
        qtd = service.recalcular_todas_correcoes_processo(
            evt_cont_proc_id=evt_cont_proc_id,
            aplicar_multa=aplicar_multa
        )
        
        return {
            "message": f"{qtd} correção(ões) recalculada(s) com sucesso",
            "quantidade": qtd
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao recalcular correções: {str(e)}"
        )


# ============================================================================
# ENDPOINTS - CÁLCULO AUTOMÁTICO 100%
# ============================================================================

@router.post("/auto100", response_model=CalcAuto100CorrecResponse, status_code=status.HTTP_201_CREATED)
def calcular_auto100_processo(
    request: CalcAuto100CorrecCreate,
    db: Session = Depends(get_db)
):
    """
    Calcula correção monetária para TODOS os tributos de um processo automaticamente
    
    Processa em lote todos os CalcTrib + InfoCRContrib do processo.
    Se algum tributo já tiver correção manual, usa esse valor.
    """
    from services.correcao_auto100_service import CorrecaoAuto100Service
    
    service = CorrecaoAuto100Service(db)
    
    try:
        resultado = service.calcular_auto100_processo(
            evt_cont_proc_id=request.evt_cont_proc_id,
            aplicar_multa=request.aplicar_multa,
            forcar_recalculo=request.forcar_recalculo
        )
        
        # Carregar detalhes
        db.refresh(resultado)
        
        return resultado
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao calcular correções automáticas: {str(e)}"
        )


@router.get("/auto100/{evt_cont_proc_id}", response_model=CalcAuto100CorrecResponse)
def buscar_auto100_processo(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Busca cálculo automático existente para um processo
    """
    from services.correcao_auto100_service import CorrecaoAuto100Service
    
    service = CorrecaoAuto100Service(db)
    resultado = service.buscar_auto100_processo(evt_cont_proc_id)
    
    if not resultado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cálculo automático não encontrado para processo {evt_cont_proc_id}"
        )
    
    return resultado


@router.delete("/auto100/{evt_cont_proc_id}")
def excluir_auto100_processo(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Exclui cálculo automático de um processo
    """
    from services.correcao_auto100_service import CorrecaoAuto100Service
    
    service = CorrecaoAuto100Service(db)
    
    try:
        excluido = service.excluir_auto100_processo(evt_cont_proc_id)
        
        if not excluido:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cálculo automático não encontrado para processo {evt_cont_proc_id}"
            )
        
        return {
            "message": f"Cálculo automático do processo {evt_cont_proc_id} excluído com sucesso"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao excluir cálculo automático: {str(e)}"
        )


# ============================================================================
# ENDPOINTS - CÁLCULO AUTOMÁTICO PARCELAMENTOS
# ============================================================================

@router.post("/autoparc", response_model=CalcAutoParcCorrecResponse, status_code=status.HTTP_201_CREATED)
def calcular_autoparc_parcela(
    request: CalcAutoParcCorrecCreate,
    db: Session = Depends(get_db)
):
    """
    Calcula correção monetária de UMA PARCELA de parcelamento.
    
    Processa todos os tipos de contribuição da parcela (INSS, GILRAT, etc).
    Respeita correções manuais se já existirem.
    
    Args:
        request: Dados da parcela (parcela, mesano_pagto, cpf, proceso, periodo, data_pagamento)
        
    Returns:
        CalcAutoParcCorrecResponse com totais e lista de detalhes
    """
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    
    try:
        resultado = CorrecaoAutoParcService.calcular_autoparc_processo(
            db=db,
            parcela=request.parcela,
            mesano_pagto=request.mesano_pagto,
            cpf=request.cpf,
            proceso=request.proceso,
            periodo=request.periodo,
            data_pagamento=request.data_pagamento,
            forcar_recalculo=request.forcar_recalculo
        )
        
        return resultado
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao calcular correção de parcelamento: {str(e)}"
        )


@router.get("/autoparc/{parcela}/{mesano_pagto}/{cpf}/{proceso}/{periodo}", response_model=CalcAutoParcCorrecResponse)
def buscar_autoparc_parcela(
    parcela: int,
    mesano_pagto: date,
    cpf: str,
    proceso: str,
    periodo: date,
    db: Session = Depends(get_db)
):
    """
    Busca cálculo existente de uma parcela específica.
    
    Args:
        parcela, mesano_pagto, cpf, proceso, periodo: Composite key da parcela
        
    Returns:
        CalcAutoParcCorrecResponse com dados da correção
    """
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    
    resultado = CorrecaoAutoParcService.buscar_autoparc_processo(
        db, parcela, mesano_pagto, cpf, proceso, periodo
    )
    
    if not resultado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cálculo de parcelamento não encontrado para parcela {parcela}"
        )
    
    return resultado


@router.delete("/autoparc/{parcela}/{mesano_pagto}/{cpf}/{proceso}/{periodo}")
def excluir_autoparc_parcela(
    parcela: int,
    mesano_pagto: date,
    cpf: str,
    proceso: str,
    periodo: date,
    db: Session = Depends(get_db)
):
    """
    Exclui cálculo de uma parcela (cascade deleta detalhes).
    
    Args:
        parcela, mesano_pagto, cpf, proceso, periodo: Composite key da parcela
        
    Returns:
        Mensagem de confirmação
    """
    from services.correcao_autoparc_service import CorrecaoAutoParcService
    
    try:
        excluido = CorrecaoAutoParcService.excluir_autoparc_processo(
            db, parcela, mesano_pagto, cpf, proceso, periodo
        )
        
        if not excluido:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cálculo de parcelamento não encontrado para parcela {parcela}"
            )
        
        return {
            "message": f"Cálculo da parcela {parcela} excluído com sucesso"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao excluir cálculo de parcelamento: {str(e)}"
        )


# ============================================================================
# ENDPOINT - STATUS DO CÁLCULO EM BACKGROUND (T5)
# ============================================================================

@router.get("/status/{evt_cont_proc_id}")
def verificar_status_correcao(
    evt_cont_proc_id: int,
    db: Session = Depends(get_db)
):
    """
    Verifica se o cálculo de correção monetária em background já finalizou.
    
    Retorna:
    - status: 'pendente' | 'concluido'
    - Se concluído, retorna resumo com totais
    """
    from models import CalcAuto100Correc
    
    resultado = db.query(CalcAuto100Correc).filter(
        CalcAuto100Correc.evt_cont_proc_id == evt_cont_proc_id
    ).first()
    
    if not resultado:
        return {
            "status": "pendente",
            "evt_cont_proc_id": evt_cont_proc_id,
            "mensagem": "Cálculo de correção monetária ainda em andamento..."
        }
    
    return {
        "status": "concluido",
        "evt_cont_proc_id": evt_cont_proc_id,
        "mensagem": "Correção monetária calculada com sucesso!",
        "resumo": {
            "total_tributos": resultado.total_tributos,
            "total_principal": float(resultado.total_principal or 0),
            "total_juros": float(resultado.total_juros or 0),
            "total_multa": float(resultado.total_multa or 0),
            "total_atualizado": float(resultado.total_atualizado or 0),
            "calculado_em": resultado.calculado_em.isoformat() if resultado.calculado_em else None
        }
    }
