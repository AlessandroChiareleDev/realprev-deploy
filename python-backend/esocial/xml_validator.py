"""
Validador de XML para eventos eSocial
"""

from lxml import etree
import os
import logging
from pathlib import Path

# Diretório dos arquivos XSD
XSD_DIR = Path(__file__).parent.parent.parent / "docs" / "layouts"

# Cache dos schemas carregados
_schemas_cache = {}


def _get_xsd_path(evento_tipo: str) -> str:
    """Retorna o caminho do XSD para um tipo de evento"""
    xsd_mapping = {
        # S-2501 - Informações de Contribuições Decorrentes de Processo Trabalhista
        'evtContProc': 'evtContProc.xsd',
        'evtInfoContribProc': 'evtContProc.xsd',
        's2501': 'evtContProc.xsd',
        
        # S-2555 - Consolidação de Contribuições Decorrentes de Processo Trabalhista
        'evtConsolidContProc': 'evtConsolidContProc.xsd',
        's2555': 'evtConsolidContProc.xsd',
        
        # S-3500 - Exclusão de Eventos - Processo Trabalhista
        'evtExcProcTrab': 'evtExcProcTrab.xsd',
        's3500': 'evtExcProcTrab.xsd',
        
        # S-5501 - Informações de Tributos Decorrentes de Processo Trabalhista
        'evtTribProcTrab': 'evtTribProcTrab.xsd',
        's5501': 'evtTribProcTrab.xsd',
    }
    
    xsd_file = xsd_mapping.get(evento_tipo)
    if xsd_file:
        xsd_path = XSD_DIR / xsd_file
        if xsd_path.exists():
            return str(xsd_path)
    return None


def _load_schema(xsd_path: str) -> etree.XMLSchema:
    """Carrega e cacheia um schema XSD"""
    if xsd_path in _schemas_cache:
        return _schemas_cache[xsd_path]
    
    try:
        with open(xsd_path, 'rb') as xsd_file:
            xsd_doc = etree.parse(xsd_file)
            schema = etree.XMLSchema(xsd_doc)
            _schemas_cache[xsd_path] = schema
            logging.info(f"[XSD-VALIDATOR] Schema carregado: {xsd_path}")
            return schema
    except Exception as e:
        logging.error(f"[XSD-VALIDATOR] Erro ao carregar schema {xsd_path}: {e}")
        return None


def validate_xml(xml_string: str, xsd_path: str = None) -> tuple[bool, list]:
    """
    Valida XML contra schema XSD (se fornecido) e verifica estrutura básica
    
    Args:
        xml_string: String contendo o XML a ser validado
        xsd_path: Caminho opcional para arquivo XSD de validação
        
    Returns:
        tuple: (is_valid, errors) - Boolean de validação e lista de erros
    """
    errors = []
    
    try:
        # Parse do XML
        xml_doc = etree.fromstring(xml_string.encode('utf-8'))
    except etree.XMLSyntaxError as e:
        errors.append(f"Erro de sintaxe XML: {str(e)}")
        return False, errors
    
    # Validação contra XSD se fornecido
    if xsd_path and os.path.exists(xsd_path):
        try:
            with open(xsd_path, 'rb') as xsd_file:
                xsd_doc = etree.parse(xsd_file)
                xsd_schema = etree.XMLSchema(xsd_doc)
                
                if not xsd_schema.validate(xml_doc):
                    for error in xsd_schema.error_log:
                        errors.append(f"Linha {error.line}: {error.message}")
                    return False, errors
        except Exception as e:
            errors.append(f"Erro ao validar contra XSD: {str(e)}")
            return False, errors
    
    # Validações básicas de estrutura eSocial
    
    # Verificar elemento raiz
    if xml_doc.tag != "eSocial" and "eSocial" not in xml_doc.tag:
        errors.append("Elemento raiz deve ser 'eSocial'")
    
    # Verificar namespace
    if 'esocial.gov.br' not in str(xml_doc.nsmap):
        errors.append("Namespace do eSocial não encontrado")
    
    # Verificar presença de evento
    eventos = xml_doc.findall(".//*[@Id]")
    if not eventos:
        errors.append("Nenhum evento com atributo 'Id' encontrado")
    
    if errors:
        return False, errors
    
    return True, []


def validate_s2501_xml(xml_string: str) -> tuple[bool, list]:
    """
    Valida XML S-2501 (evtContProc) contra o schema XSD oficial.
    
    Args:
        xml_string: Conteúdo do XML como string
        
    Returns:
        tuple: (is_valid, errors) - Boolean e lista de erros
    """
    xsd_path = _get_xsd_path('s2501')
    
    if not xsd_path:
        logging.warning("[XSD-VALIDATOR] Schema S-2501 não encontrado, pulando validação XSD")
        # Fazer validação básica se não tiver XSD
        return validate_xml(xml_string, None)
    
    return validate_xml(xml_string, xsd_path)


def validate_s2555_xml(xml_string: str) -> tuple[bool, list]:
    """
    Valida XML S-2555 (evtConsolidContProc) contra o schema XSD oficial.
    
    Args:
        xml_string: Conteúdo do XML como string
        
    Returns:
        tuple: (is_valid, errors) - Boolean e lista de erros
    """
    xsd_path = _get_xsd_path('s2555')
    
    if not xsd_path:
        logging.warning("[XSD-VALIDATOR] Schema S-2555 não encontrado, pulando validação XSD")
        return validate_xml(xml_string, None)
    
    return validate_xml(xml_string, xsd_path)


def validate_s3500_xml(xml_string: str) -> tuple[bool, list]:
    """
    Valida XML S-3500 (evtExcProcTrab) contra o schema XSD oficial.
    
    Args:
        xml_string: Conteúdo do XML como string
        
    Returns:
        tuple: (is_valid, errors) - Boolean e lista de erros
    """
    xsd_path = _get_xsd_path('s3500')
    
    if not xsd_path:
        logging.warning("[XSD-VALIDATOR] Schema S-3500 não encontrado, pulando validação XSD")
        return validate_xml(xml_string, None)
    
    return validate_xml(xml_string, xsd_path)


def validate_s5501_xml(xml_string: str) -> tuple[bool, list]:
    """
    Valida XML S-5501 (evtTribProcTrab) contra o schema XSD oficial.
    
    Args:
        xml_string: Conteúdo do XML como string
        
    Returns:
        tuple: (is_valid, errors) - Boolean e lista de erros
    """
    xsd_path = _get_xsd_path('s5501')
    
    if not xsd_path:
        logging.warning("[XSD-VALIDATOR] Schema S-5501 não encontrado, pulando validação XSD")
        return validate_xml(xml_string, None)
    
    return validate_xml(xml_string, xsd_path)


def validate_xml_structure(xml_string: str) -> dict:
    """
    Retorna informações sobre a estrutura do XML sem validação completa
    
    Args:
        xml_string: String contendo o XML
        
    Returns:
        dict: Dicionário com informações sobre o XML
    """
    try:
        xml_doc = etree.fromstring(xml_string.encode('utf-8'))
        
        # Encontrar evento
        evento = xml_doc.find(".//*[@Id]")
        evento_id = evento.get('Id') if evento is not None else None
        evento_tipo = evento.tag if evento is not None else None
        
        return {
            "valido": True,
            "evento_tipo": str(evento_tipo).replace('{http://www.esocial.gov.br/schema/evt/', '').replace('}', ''),
            "evento_id": evento_id,
            "namespace": xml_doc.nsmap.get(None, 'N/A'),
            "elementos_totais": len(xml_doc.findall(".//*"))
        }
    except Exception as e:
        return {
            "valido": False,
            "erro": str(e)
        }
