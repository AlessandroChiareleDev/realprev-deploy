"""
Módulo de modelos extras (CAEPF, Simples Nacional, etc.)
"""

from .cpf_consulta_extra import (
    CPFConsultaExtra,
    CAEPFInfo,
    SimplesNacionalInfo,
    InscricaoCAEPF,
    AtividadeCAEPF,
    EnderecoCAEPF,
    ConsultaExtraResponse,
    ConsultaExtraRequest
)

__all__ = [
    "CPFConsultaExtra",
    "CAEPFInfo", 
    "SimplesNacionalInfo",
    "InscricaoCAEPF",
    "AtividadeCAEPF",
    "EnderecoCAEPF",
    "ConsultaExtraResponse",
    "ConsultaExtraRequest"
]
