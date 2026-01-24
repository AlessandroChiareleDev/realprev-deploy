"""
Modelos Pydantic para consultas extras de CPF (CAEPF e Simples Nacional)
Plano 1 - Integração SERPRO BCadastros
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============================================
# CAEPF - Cadastro de Atividade Econômica PF
# ============================================

class AtividadeCAEPF(BaseModel):
    """Atividade econômica do CAEPF"""
    codigo: Optional[str] = None
    descricao: Optional[str] = None


class EnderecoCAEPF(BaseModel):
    """Endereço da atividade CAEPF"""
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    cep: Optional[str] = None


class InscricaoCAEPF(BaseModel):
    """Uma inscrição CAEPF"""
    numero: str = Field(..., description="Número do CAEPF (14 dígitos)")
    tipo: Optional[str] = Field(None, description="PRODUTOR_RURAL, SEG_ESPECIAL, AUTONOMO")
    situacao: str = Field(..., description="ATIVA, BAIXADA, SUSPENSA, NULA")
    data_inicio: Optional[str] = None
    data_baixa: Optional[str] = None
    atividade_principal: Optional[AtividadeCAEPF] = None
    cnaes_secundarios: List[AtividadeCAEPF] = []
    endereco: Optional[EnderecoCAEPF] = None
    cei_vinculado: Optional[str] = Field(None, description="CEI antigo se houver")


class CAEPFInfo(BaseModel):
    """Resultado da consulta CAEPF"""
    consultado: bool = False
    tem_inscricao: bool = False
    inscricoes: List[InscricaoCAEPF] = []
    data_consulta: Optional[datetime] = None
    erro: Optional[str] = None


# ============================================
# SIMPLES NACIONAL / MEI
# ============================================

class SimplesNacionalInfo(BaseModel):
    """Resultado da consulta Simples Nacional"""
    consultado: bool = False
    tem_cnpj_vinculado: bool = False
    cnpj: Optional[str] = None
    razao_social: Optional[str] = None
    
    # Simples Nacional
    optante_simples: bool = False
    data_opcao_simples: Optional[str] = None
    data_exclusao_simples: Optional[str] = None
    situacao_simples: Optional[str] = Field(None, description="OPTANTE, NAO_OPTANTE, EXCLUIDO")
    
    # SIMEI (MEI)
    optante_simei: bool = False
    data_opcao_simei: Optional[str] = None
    data_exclusao_simei: Optional[str] = None
    situacao_simei: Optional[str] = Field(None, description="ENQUADRADO, DESENQUADRADO")
    
    data_consulta: Optional[datetime] = None
    erro: Optional[str] = None


# ============================================
# DOCUMENTO COMPLETO NO MONGODB
# ============================================

class CPFConsultaExtra(BaseModel):
    """Documento completo salvo no MongoDB"""
    cpf: str = Field(..., description="CPF consultado (apenas números)")
    
    # Dados das consultas
    caepf: Optional[CAEPFInfo] = None
    simples_nacional: Optional[SimplesNacionalInfo] = None
    
    # Metadados
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    cache_valido_ate: Optional[datetime] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


# ============================================
# SCHEMAS DE RESPOSTA DA API
# ============================================

class ConsultaExtraResponse(BaseModel):
    """Resposta da API de consulta"""
    cpf: str
    caepf: Optional[CAEPFInfo] = None
    simples_nacional: Optional[SimplesNacionalInfo] = None
    from_cache: bool = False
    cache_valido_ate: Optional[datetime] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class ConsultaExtraRequest(BaseModel):
    """Request para consulta (se quiser POST)"""
    cpf: str
    force_refresh: bool = False
    consultar_caepf: bool = True
    consultar_simples: bool = True
