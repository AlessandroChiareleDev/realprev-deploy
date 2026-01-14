"""
Módulo de validação de documentos brasileiros (CPF e CNPJ)
Implementação nativa sem dependências externas
"""
from typing import Optional


def validate_cpf(cpf_number: str) -> tuple[bool, Optional[str]]:
    """
    Valida um CPF brasileiro.
    
    Args:
        cpf_number: String contendo o CPF (pode ter pontuação ou não)
    
    Returns:
        Tupla (válido, mensagem_erro)
        - (True, None) se válido
        - (False, mensagem) se inválido
    """
    if not cpf_number:
        return False, "CPF não pode estar vazio"
    
    # Remove caracteres não numéricos
    cleaned = "".join(filter(str.isdigit, cpf_number))
    
    if len(cleaned) != 11:
        return False, "CPF deve ter 11 dígitos"
    
    # Eliminar CPFs inválidos conhecidos
    if cleaned == cleaned[0] * 11:
        return False, "CPF inválido"
    
    # Validar primeiro dígito verificador
    soma = sum(int(cleaned[i]) * (10 - i) for i in range(9))
    resto = 11 - (soma % 11)
    digito1 = 0 if resto >= 10 else resto
    
    if digito1 != int(cleaned[9]):
        return False, "CPF inválido"
    
    # Validar segundo dígito verificador
    soma = sum(int(cleaned[i]) * (11 - i) for i in range(10))
    resto = 11 - (soma % 11)
    digito2 = 0 if resto >= 10 else resto
    
    if digito2 != int(cleaned[10]):
        return False, "CPF inválido"
    
    return True, None


def validate_cnpj(cnpj_number: str) -> tuple[bool, Optional[str]]:
    """
    Valida um CNPJ brasileiro.
    
    Args:
        cnpj_number: String contendo o CNPJ (pode ter pontuação ou não)
    
    Returns:
        Tupla (válido, mensagem_erro)
        - (True, None) se válido
        - (False, mensagem) se inválido
    """
    if not cnpj_number:
        return False, "CNPJ não pode estar vazio"
    
    # Remove caracteres não numéricos
    cleaned = "".join(filter(str.isdigit, cnpj_number))
    
    if len(cleaned) != 14:
        return False, "CNPJ deve ter 14 dígitos"
    
    # Eliminar CNPJs inválidos conhecidos
    if cleaned == cleaned[0] * 14:
        return False, "CNPJ inválido"
    
    # Validar primeiro dígito verificador
    multiplicadores = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cleaned[i]) * multiplicadores[i] for i in range(12))
    resto = soma % 11
    digito1 = 0 if resto < 2 else 11 - resto
    
    if digito1 != int(cleaned[12]):
        return False, "CNPJ inválido"
    
    # Validar segundo dígito verificador
    multiplicadores = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cleaned[i]) * multiplicadores[i] for i in range(13))
    resto = soma % 11
    digito2 = 0 if resto < 2 else 11 - resto
    
    if digito2 != int(cleaned[13]):
        return False, "CNPJ inválido"
    
    return True, None


def format_cpf(cpf_number: str) -> str:
    """
    Formata um CPF no padrão XXX.XXX.XXX-XX
    
    Args:
        cpf_number: String contendo apenas dígitos do CPF
    
    Returns:
        CPF formatado ou string original se inválido
    """
    cleaned = "".join(filter(str.isdigit, cpf_number))
    
    if len(cleaned) == 11:
        return f"{cleaned[:3]}.{cleaned[3:6]}.{cleaned[6:9]}-{cleaned[9:]}"
    
    return cpf_number


def format_cnpj(cnpj_number: str) -> str:
    """
    Formata um CNPJ no padrão XX.XXX.XXX/XXXX-XX
    
    Args:
        cnpj_number: String contendo apenas dígitos do CNPJ
    
    Returns:
        CNPJ formatado ou string original se inválido
    """
    cleaned = "".join(filter(str.isdigit, cnpj_number))
    
    if len(cleaned) == 14:
        return f"{cleaned[:2]}.{cleaned[2:5]}.{cleaned[5:8]}/{cleaned[8:12]}-{cleaned[12:]}"
    
    return cnpj_number


def clean_document(document: str) -> str:
    """
    Remove caracteres não numéricos de um documento (CPF ou CNPJ)
    
    Args:
        document: String contendo o documento
    
    Returns:
        String com apenas dígitos
    """
    return "".join(filter(str.isdigit, document))
