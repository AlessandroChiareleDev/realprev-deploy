"""
Rotas para consultas extras de CPF (CAEPF e Simples Nacional)
Plano 1 - Integração SERPRO BCadastros
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging

from database import get_db
from services.caepf_simples_service import CAEPFSimplesService
from models_extra.cpf_consulta_extra import ConsultaExtraResponse

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/consulta-extra",
    tags=["Consultas Extras (CAEPF/Simples)"]
)


@router.get(
    "/{cpf}",
    response_model=ConsultaExtraResponse,
    summary="Consulta CAEPF e Simples Nacional",
    description="""
    Consulta CAEPF e Simples Nacional para um CPF.
    
    **CAEPF** (Cadastro de Atividade Econômica da Pessoa Física):
    - Substitui o antigo CEI
    - Usado por produtores rurais, segurados especiais, autônomos
    
    **Simples Nacional / MEI**:
    - Verifica se o CPF possui MEI vinculado
    - Retorna situação do Simples Nacional
    
    **Cache**: Resultados são salvos por 30 dias para evitar consultas repetidas.
    """
)
async def consultar_cpf_extras(
    cpf: str,
    force: bool = Query(False, description="Se True, ignora cache e reconsulta as APIs"),
    caepf: bool = Query(True, description="Se deve consultar CAEPF"),
    simples: bool = Query(True, description="Se deve consultar Simples Nacional"),
    db: Session = Depends(get_db)
):
    """
    Consulta CAEPF e Simples Nacional para um CPF.
    """
    try:
        service = CAEPFSimplesService(db)
        
        resultado = await service.consultar_cpf_completo(
            cpf=cpf,
            force_refresh=force,
            consultar_caepf=caepf,
            consultar_simples=simples
        )
        
        return resultado
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na consulta extra: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@router.get(
    "/{cpf}/caepf",
    summary="Consulta apenas CAEPF",
    description="Consulta apenas informacoes de CAEPF para o CPF informado."
)
async def consultar_apenas_caepf(cpf: str, db: Session = Depends(get_db)):
    """Consulta apenas CAEPF"""
    try:
        service = CAEPFSimplesService(db)
        
        resultado = await service._consultar_caepf(
            service._limpar_cpf(cpf)
        )
        
        return resultado.dict()
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na consulta CAEPF: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@router.get(
    "/{cpf}/simples",
    summary="Consulta apenas Simples Nacional",
    description="Consulta apenas Simples Nacional para o CPF informado."
)
async def consultar_apenas_simples(
    cpf: str,
    cnpj: Optional[str] = Query(None, description="CNPJ especifico para consultar (opcional)"),
    db: Session = Depends(get_db)
):
    """Consulta apenas Simples Nacional."""
    try:
        service = CAEPFSimplesService(db)
        
        if cnpj:
            cnpj_limpo = "".join(c for c in cnpj if c.isdigit())
            resultado = await service._consultar_simples_cnpj(cnpj_limpo)
            return resultado or {"erro": "CNPJ nao encontrado ou nao e optante"}
        else:
            resultado = await service._consultar_simples_por_cpf(
                service._limpar_cpf(cpf)
            )
            return resultado.dict()
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erro na consulta Simples: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@router.delete(
    "/{cpf}/cache",
    summary="Limpa cache de um CPF",
    description="Remove os dados em cache de um CPF especifico."
)
async def limpar_cache(cpf: str, db: Session = Depends(get_db)):
    """Remove cache de um CPF especifico"""
    try:
        service = CAEPFSimplesService(db)
        
        removido = await service.limpar_cache_cpf(cpf)
        
        return {
            "success": removido,
            "message": "Cache removido" if removido else "CPF nao encontrado no cache"
        }
        
    except Exception as e:
        logger.error(f"Erro ao limpar cache: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@router.get(
    "/util/cpf-to-cnpj/{cpf}",
    summary="Converte CPF para CNPJ MEI",
    description="Utilitario que calcula o possivel CNPJ MEI a partir de um CPF."
)
async def converter_cpf_cnpj_mei(cpf: str, db: Session = Depends(get_db)):
    """Converte CPF para possivel CNPJ MEI."""
    try:
        service = CAEPFSimplesService(db)
        
        cpf_limpo = service._limpar_cpf(cpf)
        cnpj_mei = service._cpf_para_cnpj_mei(cpf_limpo)
        
        if not cnpj_mei:
            raise HTTPException(status_code=400, detail="CPF invalido")
        
        cnpj_formatado = f"{cnpj_mei[:2]}.{cnpj_mei[2:5]}.{cnpj_mei[5:8]}/{cnpj_mei[8:12]}-{cnpj_mei[12:]}"
        
        return {
            "cpf": cpf_limpo,
            "cpf_formatado": f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}",
            "cnpj_mei": cnpj_mei,
            "cnpj_mei_formatado": cnpj_formatado
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro na conversao: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")
