"""
Schemas Pydantic para Correção Monetária (SELIC + Multa)
"""

from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime, date
from typing import Optional, List

orm_config = ConfigDict(from_attributes=True, populate_by_name=True)


# ============================================================================
# SCHEMAS DE CORREÇÃO MONETÁRIA (SELIC + MULTA)
# ============================================================================

class LancManuCorrecBase(BaseModel):
    """Schema base para correção de lançamento manual"""
    perRef: str
    perApurPgto: str
    vrCR_original: float
    vencimento_original: date
    percentual_selic: float
    dias_atraso: int
    multa_percentual: float
    vrCR_atualizado: float
    valor_juros: float
    valor_multa: float
    
    model_config = orm_config


class LancManuCorrecCreate(BaseModel):
    """Schema para criar correção de lançamento manual"""
    calc_trib_id: int
    info_cr_contrib_id: int
    evt_cont_proc_id: int
    aplicar_multa: bool = False


class LancManuCorrecResponse(LancManuCorrecBase):
    """Schema de resposta com correção calculada"""
    id: int
    calc_trib_id: int
    info_cr_contrib_id: int
    evt_cont_proc_id: int
    calculado_em: datetime
    
    model_config = orm_config


class CorrecaoCalculoRequest(BaseModel):
    """Request para cálculo de correção sem salvar"""
    valor_principal: float
    data_competencia: str  # MM/YYYY ou YYYY-MM-DD
    data_pagamento: str    # MM/YYYY ou YYYY-MM-DD
    aplicar_multa: bool = False
    
    @field_validator('valor_principal')
    @classmethod
    def validate_valor(cls, v):
        if v <= 0:
            raise ValueError("Valor principal deve ser maior que zero")
        return v


class CorrecaoCalculoResponse(BaseModel):
    """Response do cálculo de correção"""
    principal: float
    juros: float
    multa: float
    total: float
    percentual_selic: float
    dias_atraso: int
    multa_percentual: float
    vencimento_original: str  # YYYY-MM-DD
    data_competencia: str     # YYYY-MM-DD
    data_pagamento: str       # YYYY-MM-DD


class ResumoCorrecoesProcesso(BaseModel):
    """Resumo das correções de um processo"""
    quantidade: int
    total_principal: float
    total_juros: float
    total_multa: float
    total_geral: float
    percentual_medio_selic: float
    dias_medio_atraso: int


# ============================================================================
# SCHEMAS DE CÁLCULO AUTOMÁTICO 100%
# ============================================================================

class CalcAuto100CorrecDetalheResponse(BaseModel):
    """Schema de resposta para detalhe de correção automática"""
    id: int
    calc_trib_id: int
    info_cr_contrib_id: int
    perRef: str
    perApurPgto: str
    vrCR_original: float
    vencimento_original: date
    percentual_selic: float
    dias_atraso: int
    multa_percentual: float
    valor_juros: float
    valor_multa: float
    vrCR_atualizado: float
    origem_calculo: str  # 'manual' ou 'automatico'
    
    model_config = orm_config


class CalcAuto100CorrecResponse(BaseModel):
    """Schema de resposta para cálculo automático 100%"""
    id: int
    evt_cont_proc_id: int
    total_tributos: int
    total_principal: float
    total_juros: float
    total_multa: float
    total_atualizado: float
    multa_aplicada: bool
    calculado_em: datetime
    recalculado_em: Optional[datetime] = None
    observacoes: Optional[str] = None
    detalhes: List[CalcAuto100CorrecDetalheResponse] = []
    
    model_config = orm_config


class CalcAuto100CorrecCreate(BaseModel):
    """Schema para criar/recalcular cálculo automático"""
    evt_cont_proc_id: int
    aplicar_multa: bool = False
    forcar_recalculo: bool = False


# ============================================================================
# SCHEMAS DE CÁLCULO AUTOMÁTICO PARCELAMENTOS
# ============================================================================

class CalcAutoParcCorrecDetalheResponse(BaseModel):
    """Schema de resposta para detalhe de correção de parcelamento"""
    id: int
    tipo_contribuicao: str
    codigo_receita: str
    valor_base: float
    percentual_selic: float
    dias_atraso: int
    multa_percentual: float
    valor_juros: float
    valor_multa: float
    valor_atualizado: float
    
    model_config = orm_config


class CalcAutoParcCorrecResponse(BaseModel):
    """Schema de resposta para cálculo automático de parcelamento"""
    id: int
    parcela: int
    mesano_pagto: date
    cpf: str
    proceso: str
    periodo: date
    evt_cont_proc_id: int
    vencimento_original: date
    total_principal: float
    total_juros: float
    total_multa: float
    total_atualizado: float
    calculado_em: datetime
    recalculado_em: Optional[datetime] = None
    detalhes: List[CalcAutoParcCorrecDetalheResponse] = []
    
    model_config = orm_config


class CalcAutoParcCorrecCreate(BaseModel):
    """Schema para criar/recalcular cálculo automático de parcelamento"""
    parcela: int
    mesano_pagto: date
    cpf: str
    proceso: str
    periodo: date
    data_pagamento: date
    forcar_recalculo: bool = False
