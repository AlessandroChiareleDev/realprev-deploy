"""
Router para Relatórios de Correção Monetária

Endpoints para busca e exportação de relatórios em PDF, Excel e CSV
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import io

from database import get_db
from models import EvtContProc, CalcAuto100Correc, CalcAutoParcCorrec, IdeTrab
from services.relatorio_pdf_service import gerar_relatorio_pdf
from services.relatorio_excel_service import gerar_relatorio_excel
from services.relatorio_csv_service import gerar_relatorio_csv
from services.relatorio_dctfweb_service import gerar_relatorio_dctfweb

router = APIRouter(prefix="/api/relatorios", tags=["Relatórios"])


@router.get("/buscar")
def buscar_processos(
    filtro: Optional[str] = Query(None, description="Número do processo ou CPF"),
    db: Session = Depends(get_db)
):
    """
    Busca processos por número do processo ou CPF
    
    Args:
        filtro: Número do processo (ex: "0001234-56.2020.5.02.0001") ou CPF (ex: "12345678901")
    
    Returns:
        Lista de processos encontrados com informações de cálculo
    """
    if not filtro:
        raise HTTPException(status_code=400, detail="Parâmetro 'filtro' obrigatório")
    
    # Remover caracteres especiais para busca flexível
    filtro_limpo = filtro.replace(".", "").replace("-", "").replace("/", "")
    
    # Tentar buscar por número de processo
    processos = db.query(EvtContProc).filter(
        EvtContProc.nrProcTrab.contains(filtro_limpo)
    ).all()
    
    # Se não encontrou, tentar por CPF
    if not processos:
        ide_trabs = db.query(IdeTrab).filter(
            IdeTrab.cpfTrab == filtro_limpo
        ).all()
        
        if ide_trabs:
            evt_ids = [it.evt_cont_proc_id for it in ide_trabs]
            processos = db.query(EvtContProc).filter(
                EvtContProc.id.in_(evt_ids)
            ).all()
    
    if not processos:
        raise HTTPException(status_code=404, detail="Nenhum processo encontrado")
    
    # Montar resposta com informações de cálculo
    resultado = []
    for proc in processos:
        # Buscar cálculo 100%
        calc_auto100 = db.query(CalcAuto100Correc).filter(
            CalcAuto100Correc.evt_cont_proc_id == proc.id
        ).first()
        
        # Buscar parcelamento
        calc_parc = db.query(CalcAutoParcCorrec).filter(
            CalcAutoParcCorrec.evt_cont_proc_id == proc.id
        ).count()
        
        # Buscar CPF do primeiro trabalhador
        primeiro_trab = db.query(IdeTrab).filter(
            IdeTrab.evt_cont_proc_id == proc.id
        ).first()
        
        # Formatar perApurPgto (pode ser string ou datetime)
        per_apuracao = None
        if proc.perApurPgto:
            if hasattr(proc.perApurPgto, 'strftime'):
                per_apuracao = proc.perApurPgto.strftime("%m/%Y")
            else:
                per_apuracao = str(proc.perApurPgto)
        
        resultado.append({
            "id": proc.id,
            "nrProcTrab": proc.nrProcTrab,
            "perApurPgto": per_apuracao,
            "cpfTrab": primeiro_trab.cpfTrab if primeiro_trab else None,
            "tem_calculo_auto100": calc_auto100 is not None,
            "total_atualizado": float(calc_auto100.total_atualizado) if calc_auto100 else None,
            "tem_parcelamento": calc_parc > 0,
            "num_parcelas": calc_parc
        })
    
    return resultado


@router.get("/listar")
def listar_todos_processos(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Lista todos os processos com cálculos (paginado)
    
    Args:
        skip: Quantidade de registros para pular
        limit: Quantidade máxima de registros a retornar
    
    Returns:
        Lista de processos com informações de cálculo
    """
    try:
        # Buscar todos os IDs de processos que têm cálculo
        ids_com_calculo = db.query(CalcAuto100Correc.evt_cont_proc_id).distinct().all()
        ids_com_calculo = [id_tuple[0] for id_tuple in ids_com_calculo]
        
        # Se não há cálculos, retornar lista vazia
        if not ids_com_calculo:
            return {
                "total": 0,
                "skip": skip,
                "limit": limit,
                "processos": []
            }
        
        # Buscar processos
        processos_com_calculo = db.query(EvtContProc).filter(
            EvtContProc.id.in_(ids_com_calculo)
        ).offset(skip).limit(limit).all()
        
        resultado = []
        for proc in processos_com_calculo:
            try:
                calc_auto100 = db.query(CalcAuto100Correc).filter(
                    CalcAuto100Correc.evt_cont_proc_id == proc.id
                ).first()
                
                calc_parc = db.query(CalcAutoParcCorrec).filter(
                    CalcAutoParcCorrec.evt_cont_proc_id == proc.id
                ).count()
                
                primeiro_trab = db.query(IdeTrab).filter(
                    IdeTrab.evt_cont_proc_id == proc.id
                ).first()
                
                # Formatar perApurPgto (pode ser string ou datetime)
                per_apuracao = None
                if proc.perApurPgto:
                    if hasattr(proc.perApurPgto, 'strftime'):
                        per_apuracao = proc.perApurPgto.strftime("%m/%Y")
                    else:
                        per_apuracao = str(proc.perApurPgto)
                
                # Formatar calculado_em
                data_calculo = None
                if calc_auto100 and calc_auto100.calculado_em:
                    if hasattr(calc_auto100.calculado_em, 'strftime'):
                        data_calculo = calc_auto100.calculado_em.strftime("%d/%m/%Y %H:%M")
                    else:
                        data_calculo = str(calc_auto100.calculado_em)
                
                resultado.append({
                    "id": proc.id,
                    "nrProcTrab": proc.nrProcTrab or "N/A",
                    "perApurPgto": per_apuracao,
                    "cpfTrab": primeiro_trab.cpfTrab if primeiro_trab else None,
                    "tem_calculo_auto100": calc_auto100 is not None,
                    "total_atualizado": float(calc_auto100.total_atualizado) if calc_auto100 and calc_auto100.total_atualizado else 0.0,
                    "tem_parcelamento": calc_parc > 0,
                    "num_parcelas": calc_parc,
                    "calculado_em": data_calculo
                })
            except Exception as e:
                # Log do erro mas continua processando outros registros
                print(f"Erro ao processar processo {proc.id}: {str(e)}")
                continue
        
        return {
            "total": len(ids_com_calculo),
            "skip": skip,
            "limit": limit,
            "processos": resultado
        }
    except Exception as e:
        print(f"Erro geral em listar_todos_processos: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao listar processos: {str(e)}")


@router.get("/resumo/{evt_cont_proc_id}/pdf")
def download_pdf(evt_cont_proc_id: int, db: Session = Depends(get_db)):
    """
    Gera e baixa relatório PDF de correção monetária
    
    Args:
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Arquivo PDF para download
    """
    # Buscar dados do processo
    processo = db.query(EvtContProc).filter(EvtContProc.id == evt_cont_proc_id).first()
    if not processo:
        raise HTTPException(status_code=404, detail="Processo não encontrado")
    
    # Gerar PDF
    pdf_bytes = gerar_relatorio_pdf(db, evt_cont_proc_id)
    
    # Retornar como stream
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=correcao_{processo.nrProcTrab.replace('/', '_')}.pdf"
        }
    )


@router.get("/resumo/{evt_cont_proc_id}/excel")
def download_excel(evt_cont_proc_id: int, db: Session = Depends(get_db)):
    """
    Gera e baixa relatório Excel de correção monetária
    
    Args:
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Arquivo Excel para download
    """
    processo = db.query(EvtContProc).filter(EvtContProc.id == evt_cont_proc_id).first()
    if not processo:
        raise HTTPException(status_code=404, detail="Processo não encontrado")
    
    # Gerar Excel
    excel_bytes = gerar_relatorio_excel(db, evt_cont_proc_id)
    
    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=correcao_{processo.nrProcTrab.replace('/', '_')}.xlsx"
        }
    )


@router.get("/resumo/{evt_cont_proc_id}/csv")
def download_csv(evt_cont_proc_id: int, db: Session = Depends(get_db)):
    """
    Gera e baixa relatório CSV de correção monetária
    
    Args:
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Arquivo CSV para download
    """
    processo = db.query(EvtContProc).filter(EvtContProc.id == evt_cont_proc_id).first()
    if not processo:
        raise HTTPException(status_code=404, detail="Processo não encontrado")
    
    # Gerar CSV
    csv_content = gerar_relatorio_csv(db, evt_cont_proc_id)
    
    return StreamingResponse(
        io.BytesIO(csv_content.encode('utf-8-sig')),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=correcao_{processo.nrProcTrab.replace('/', '_')}.csv"
        }
    )


@router.get("/resumo/{evt_cont_proc_id}/dctfweb")
def download_dctfweb(evt_cont_proc_id: int, db: Session = Depends(get_db)):
    """
    Gera e baixa relatório no estilo DCTFWeb (Declaração de Débitos e Créditos Tributários Federais)
    
    Args:
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Arquivo PDF estilo DCTFWeb para download
    """
    processo = db.query(EvtContProc).filter(EvtContProc.id == evt_cont_proc_id).first()
    if not processo:
        raise HTTPException(status_code=404, detail="Processo não encontrado")
    
    # Gerar PDF DCTFWeb
    pdf_bytes = gerar_relatorio_dctfweb(db, evt_cont_proc_id)
    
    # Retornar como stream
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=dctfweb_{processo.nrProcTrab.replace('/', '_')}.pdf"
        }
    )
