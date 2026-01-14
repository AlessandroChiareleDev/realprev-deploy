"""
Validador de XML para eventos eSocial
"""

from lxml import etree
import os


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
