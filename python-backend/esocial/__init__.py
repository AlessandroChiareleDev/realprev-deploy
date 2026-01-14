"""
Módulo eSocial - Geração, validação e assinatura de XMLs para eventos eSocial
"""

from .xml_generator import generate_s2501_xml
from .xml_validator import validate_xml

__all__ = ['generate_s2501_xml', 'validate_xml']
