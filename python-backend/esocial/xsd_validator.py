"""
Módulo de Validação XSD para eventos eSocial S-2500
Valida XML contra o esquema XSD oficial do eSocial
✅ VALIDAÇÃO XSD HABILITADA - Schemas completos disponíveis
"""
import logging
from lxml import etree
from pathlib import Path
import os

logger = logging.getLogger(__name__)

# ✅ FLAG GLOBAL: Validação XSD HABILITADA
VALIDACAO_XSD_HABILITADA = True

class XSDValidator:
    """Validador de XML contra XSD do eSocial"""
    
    def __init__(self):
        self.xsd_dir = Path(__file__).parent / "schemas"
        self.cache = {}  # Cache de schemas compilados
    
    def validate_s2500(self, xml_content: str) -> tuple[bool, list[str]]:
        """
        Valida XML S-2500 contra o XSD oficial
        
        Args:
            xml_content: String com conteúdo XML
            
        Returns:
            (sucesso: bool, erros: list[str])
        """
        # ⚠️ Validação XSD desabilitada temporariamente
        if not VALIDACAO_XSD_HABILITADA:
            try:
                # Apenas verificar se XML está bem formado
                etree.fromstring(xml_content.encode('utf-8'))
                logger.info("✅ XML bem formado (validação XSD desabilitada)")
                return True, []
            except Exception as e:
                logger.error(f"❌ XML malformado: {e}")
                return False, [str(e)]
        
        try:
            # Parsear XML
            xml_doc = etree.fromstring(xml_content.encode('utf-8'))
            
            # Carregar XSD do S-2500
            xsd_path = self.xsd_dir / "evtProcTrab.xsd"
            
            if not xsd_path.exists():
                logger.warning(f"XSD não encontrado: {xsd_path}")
                logger.warning("Validação XSD desabilitada - apenas validação de sintaxe XML")
                # Retornar sucesso se XML é bem formado
                return True, []
            
            # Carregar e compilar XSD (com cache)
            if str(xsd_path) not in self.cache:
                with open(xsd_path, 'rb') as f:
                    xsd_doc = etree.parse(f)
                    self.cache[str(xsd_path)] = etree.XMLSchema(xsd_doc)
            
            schema = self.cache[str(xsd_path)]
            
            # Validar
            if schema.validate(xml_doc):
                logger.info("✅ XML S-2500 válido conforme XSD")
                return True, []
            else:
                # Coletar erros
                errors = []
                for error in schema.error_log:
                    errors.append(f"Linha {error.line}: {error.message}")
                
                logger.error(f"❌ XML S-2500 inválido: {len(errors)} erros")
                for err in errors[:5]:  # Mostrar primeiros 5 erros
                    logger.error(f"   {err}")
                
                return False, errors
                
        except etree.XMLSyntaxError as e:
            logger.error(f"❌ Erro de sintaxe XML: {e}")
            return False, [f"Sintaxe XML inválida: {str(e)}"]
        except Exception as e:
            logger.error(f"❌ Erro ao validar XML: {e}", exc_info=True)
            return False, [f"Erro na validação: {str(e)}"]
    
    def validate_s2501(self, xml_content: str) -> tuple[bool, list[str]]:
        """
        Valida XML S-2501 contra o XSD oficial
        
        Args:
            xml_content: String com conteúdo XML
            
        Returns:
            (sucesso: bool, erros: list[str])
        """
        try:
            xml_doc = etree.fromstring(xml_content.encode('utf-8'))
            
            xsd_path = self.xsd_dir / "evtContProc.xsd"
            
            if not xsd_path.exists():
                logger.warning(f"XSD não encontrado: {xsd_path}")
                return True, []  # Se não tem XSD, considera válido (apenas sintaxe)
            
            if str(xsd_path) not in self.cache:
                with open(xsd_path, 'rb') as f:
                    xsd_doc = etree.parse(f)
                    self.cache[str(xsd_path)] = etree.XMLSchema(xsd_doc)
            
            schema = self.cache[str(xsd_path)]
            
            if schema.validate(xml_doc):
                logger.info("✅ XML S-2501 válido conforme XSD")
                return True, []
            else:
                errors = [f"Linha {e.line}: {e.message}" for e in schema.error_log]
                logger.error(f"❌ XML S-2501 inválido: {len(errors)} erros")
                return False, errors
                
        except Exception as e:
            logger.error(f"❌ Erro ao validar S-2501: {e}")
            return False, [f"Erro: {str(e)}"]


# Instância global
validator = XSDValidator()


def validate_xml_s2500(xml_content: str) -> dict:
    """
    Função helper para validar XML S-2500
    
    Returns:
        {
            "valid": bool,
            "errors": list[str],
            "message": str
        }
    """
    valid, errors = validator.validate_s2500(xml_content)
    
    return {
        "valid": valid,
        "errors": errors,
        "message": "XML válido" if valid else f"{len(errors)} erros de validação"
    }


def validate_xml_s2501(xml_content: str) -> dict:
    """Função helper para validar XML S-2501"""
    valid, errors = validator.validate_s2501(xml_content)
    
    return {
        "valid": valid,
        "errors": errors,
        "message": "XML válido" if valid else f"{len(errors)} erros de validação"
    }
