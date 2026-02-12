"""
Serviço de consulta CAEPF e Simples Nacional
Plano 1 - Versão com APIs Públicas Gratuitas

APIs utilizadas:
- CNPJá (open.cnpja.com) - Gratuita, sem cadastro, inclui Simples/MEI
- SERPRO BCadastros - Para CAEPF (requer credenciais)

Estratégia:
1. Simples Nacional: Usa CNPJá (gratuito)
2. CAEPF: Tenta SERPRO (se tiver credenciais), senão retorna "não disponível"
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

import json as _json
import httpx
from dotenv import load_dotenv

import models
from models_extra.cpf_consulta_extra import (
    CAEPFInfo,
    SimplesNacionalInfo,
    InscricaoCAEPF,
    AtividadeCAEPF,
    EnderecoCAEPF,
    CPFConsultaExtra,
    ConsultaExtraResponse
)

load_dotenv()

logger = logging.getLogger(__name__)


class CAEPFSimplesService:
    """
    Serviço para consultar CAEPF e Simples Nacional
    
    Usa APIs públicas gratuitas quando possível:
    - CNPJá: Simples Nacional / MEI (gratuito)
    - SERPRO: CAEPF (requer credenciais)
    """
    
    # Configuração de cache
    CACHE_DIAS = 30
    COLLECTION_NAME = "cpf_consultas_extras"
    
    # API CNPJá (gratuita, 5 req/min)
    CNPJA_URL = "https://open.cnpja.com/office"
    
    # SERPRO BCadastros (requer credenciais)
    SERPRO_CAEPF_URL = "https://gateway.apiserpro.serpro.gov.br/consulta-caepf/v1/caepf"
    
    def __init__(self, db, environment: str = "production"):
        """
        Inicializa o servico
        
        Args:
            db: SQLAlchemy Session
            environment: "production" ou "trial"
        """
        self.db = db
        self.environment = environment
        
        # Verificar se tem credenciais SERPRO
        self.serpro_consumer_key = os.getenv("SERPRO_CAEPF_CONSUMER_KEY") or os.getenv("SERPRO_CNPJ_CONSUMER_KEY")
        self.serpro_consumer_secret = os.getenv("SERPRO_CAEPF_SECRET") or os.getenv("SERPRO_CNPJ_SECRET")
        self.has_serpro_credentials = bool(self.serpro_consumer_key and self.serpro_consumer_secret)
        
        if self.has_serpro_credentials:
            logger.info("CAEPFSimplesService: Credenciais SERPRO encontradas")
        else:
            logger.warning("CAEPFSimplesService: Sem credenciais SERPRO - CAEPF não disponível")
        
        logger.info(f"CAEPFSimplesService inicializado (env={environment})")
    
    # =========================================================================
    # MÉTODO PRINCIPAL
    # =========================================================================
    
    async def consultar_cpf_completo(
        self, 
        cpf: str, 
        force_refresh: bool = False,
        consultar_caepf: bool = True,
        consultar_simples: bool = True
    ) -> ConsultaExtraResponse:
        """
        Consulta completa de CAEPF e Simples Nacional para um CPF.
        Usa cache se disponível e não expirado.
        
        Args:
            cpf: CPF a consultar (com ou sem formatação)
            force_refresh: Se True, ignora cache e reconsulta APIs
            consultar_caepf: Se deve consultar CAEPF
            consultar_simples: Se deve consultar Simples Nacional
            
        Returns:
            ConsultaExtraResponse com os dados encontrados
        """
        cpf_limpo = self._limpar_cpf(cpf)
        
        if not self._validar_cpf(cpf_limpo):
            raise ValueError(f"CPF inválido: {cpf}")
        
        # 1. Verificar cache
        if not force_refresh:
            cache = self._buscar_cache(cpf_limpo)
            if cache and not self._cache_expirado(cache):
                logger.info(f"Retornando dados do cache para CPF {cpf_limpo[:3]}***")
                return ConsultaExtraResponse(
                    cpf=cpf_limpo,
                    caepf=CAEPFInfo(**cache["caepf"]) if cache.get("caepf") else None,
                    simples_nacional=SimplesNacionalInfo(**cache["simples_nacional"]) if cache.get("simples_nacional") else None,
                    from_cache=True,
                    cache_valido_ate=cache.get("cache_valido_ate")
                )
        
        # 2. Consultar APIs
        agora = datetime.utcnow()
        
        caepf_info = None
        simples_info = None
        
        if consultar_caepf:
            caepf_info = await self._consultar_caepf(cpf_limpo)
        
        if consultar_simples:
            simples_info = await self._consultar_simples_por_cpf(cpf_limpo)
        
        # 3. Montar resposta
        cache_valido_ate = agora + timedelta(days=self.CACHE_DIAS)
        
        resultado = ConsultaExtraResponse(
            cpf=cpf_limpo,
            caepf=caepf_info,
            simples_nacional=simples_info,
            from_cache=False,
            cache_valido_ate=cache_valido_ate
        )
        
        # 4. Salvar no cache
        self._salvar_cache(cpf_limpo, {
            "cpf": cpf_limpo,
            "caepf": caepf_info.dict() if caepf_info else None,
            "simples_nacional": simples_info.dict() if simples_info else None,
            "created_at": agora,
            "updated_at": agora,
            "cache_valido_ate": cache_valido_ate
        })
        
        return resultado
    
    # =========================================================================
    # CONSULTA CAEPF (SERPRO - requer credenciais)
    # =========================================================================
    
    async def _consultar_caepf(self, cpf: str) -> CAEPFInfo:
        """
        Consulta CAEPF no SERPRO BCadastros
        
        CAEPF = Cadastro de Atividade Econômica da Pessoa Física
        Substitui o antigo CEI para produtores rurais, segurados especiais, etc.
        
        NOTA: Requer credenciais SERPRO. Sem credenciais, retorna "não disponível".
        """
        resultado = CAEPFInfo(
            consultado=True,
            tem_inscricao=False,
            inscricoes=[],
            data_consulta=datetime.utcnow(),
            erro=None
        )
        
        # Verificar se tem credenciais
        if not self.has_serpro_credentials:
            resultado.erro = "CAEPF não disponível: credenciais SERPRO não configuradas. Contrate em loja.serpro.gov.br"
            logger.warning(f"CAEPF: Sem credenciais para consultar CPF {cpf[:3]}***")
            return resultado
        
        try:
            # TODO: Implementar quando tiver credenciais SERPRO
            # Por enquanto, retorna que não está disponível
            resultado.erro = "CAEPF: Integração SERPRO pendente - contrate em loja.serpro.gov.br"
            return resultado
            
        except Exception as e:
            resultado.erro = f"Erro: {str(e)}"
            logger.error(f"CAEPF error: {e}")
        
        return resultado
    
    # =========================================================================
    # CONSULTA SIMPLES NACIONAL (CNPJá - gratuito)
    # =========================================================================
    
    async def _consultar_simples_por_cpf(self, cpf: str) -> SimplesNacionalInfo:
        """
        Consulta Simples Nacional a partir de um CPF usando API CNPJá (gratuita).
        
        Estratégia:
        1. Calcular possível CNPJ MEI (CPF + 0001 + DV)
        2. Consultar CNPJá com esse CNPJ
        
        MEI: CNPJ = CPF + "0001" + 2 dígitos verificadores
        """
        resultado = SimplesNacionalInfo(
            consultado=True,
            tem_cnpj_vinculado=False,
            data_consulta=datetime.utcnow(),
            erro=None
        )
        
        try:
            # Calcular possível CNPJ MEI
            cnpj_mei = self._cpf_para_cnpj_mei(cpf)
            
            if not cnpj_mei:
                resultado.erro = "Não foi possível calcular CNPJ MEI"
                return resultado
            
            logger.info(f"Consultando CNPJ MEI: {cnpj_mei[:8]}*** na CNPJá")
            
            # Consultar CNPJá (API pública gratuita)
            dados = await self._consultar_cnpja(cnpj_mei)
            
            if dados and not dados.get("erro"):
                # Verificar se é MEI/Simples
                simples_data = dados.get("simples")
                
                if simples_data:
                    resultado.tem_cnpj_vinculado = True
                    resultado.cnpj = cnpj_mei
                    resultado.razao_social = dados.get("company", {}).get("name") or dados.get("alias")
                    
                    # Simples Nacional
                    resultado.optante_simples = simples_data.get("optante", False) or simples_data.get("simples", False)
                    resultado.data_opcao_simples = simples_data.get("since") or simples_data.get("dataSimplesInicio")
                    resultado.situacao_simples = "OPTANTE" if resultado.optante_simples else "NAO_OPTANTE"
                    
                    # MEI (SIMEI)
                    resultado.optante_simei = simples_data.get("mei", False) or simples_data.get("optanteMei", False)
                    resultado.data_opcao_simei = simples_data.get("meiSince") or simples_data.get("dataMeiInicio")
                    resultado.situacao_simei = "ENQUADRADO" if resultado.optante_simei else "NAO_ENQUADRADO"
                    
                    logger.info(f"Encontrado: {resultado.razao_social} | Simples={resultado.optante_simples} | MEI={resultado.optante_simei}")
                else:
                    # CNPJ existe mas não tem dados de Simples
                    resultado.tem_cnpj_vinculado = True
                    resultado.cnpj = cnpj_mei
                    resultado.razao_social = dados.get("company", {}).get("name") or dados.get("alias")
                    resultado.optante_simples = False
                    resultado.optante_simei = False
                    resultado.situacao_simples = "NAO_OPTANTE"
                    resultado.situacao_simei = "NAO_ENQUADRADO"
            elif dados and dados.get("erro"):
                resultado.erro = dados.get("erro")
            else:
                # CNPJ não encontrado - provavelmente CPF não tem MEI
                logger.info(f"CPF {cpf[:3]}*** não possui MEI vinculado (CNPJ {cnpj_mei[:8]}*** não encontrado)")
            
        except Exception as e:
            resultado.erro = str(e)
            logger.error(f"Simples error: {e}")
        
        return resultado
    
    async def _consultar_cnpja(self, cnpj: str) -> Optional[Dict[str, Any]]:
        """
        Consulta a API pública CNPJá (gratuita, 5 req/min)
        
        Endpoint: GET https://open.cnpja.com/office/{cnpj}
        """
        try:
            url = f"{self.CNPJA_URL}/{cnpj}"
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    url,
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "eSocial-S2500-System/1.0"
                    }
                )
                
                logger.info(f"CNPJá response status: {response.status_code}")
                
                if response.status_code == 404:
                    return None  # CNPJ não encontrado
                
                if response.status_code == 429:
                    logger.warning("CNPJá: Rate limit atingido (5 req/min)")
                    return {"erro": "Rate limit - aguarde 1 minuto"}
                
                if response.status_code == 200:
                    return response.json()
                
                logger.warning(f"CNPJá erro: {response.status_code} - {response.text}")
                return None
                
        except httpx.TimeoutException:
            logger.error("CNPJá timeout")
            return {"erro": "Timeout"}
        except Exception as e:
            logger.error(f"CNPJá error: {e}")
            return {"erro": str(e)}
    
    async def _consultar_simples_cnpj(self, cnpj: str) -> Optional[Dict[str, Any]]:
        """Consulta Simples Nacional por CNPJ usando CNPJá"""
        dados = await self._consultar_cnpja(cnpj)
        
        if not dados or dados.get("erro"):
            return dados
        
        simples = dados.get("simples", {})
        
        return {
            "razao_social": dados.get("company", {}).get("name") or dados.get("alias"),
            "optante_simples": simples.get("optante", False) or simples.get("simples", False),
            "optante_simei": simples.get("mei", False),
            "data_opcao_simples": simples.get("since"),
            "data_opcao_simei": simples.get("meiSince"),
            "situacao_simples": "OPTANTE" if simples.get("optante") else "NAO_OPTANTE",
            "situacao_simei": "ENQUADRADO" if simples.get("mei") else "NAO_ENQUADRADO",
        }
    
    # =========================================================================
    # UTILITÁRIOS
    # =========================================================================
    
    def _cpf_para_cnpj_mei(self, cpf: str) -> Optional[str]:
        """
        Converte CPF para possível CNPJ MEI.
        MEI: CNPJ = CPF + "0001" + 2 dígitos verificadores
        
        Exemplo: CPF 12345678901 -> CNPJ 12345678000199
        """
        if len(cpf) != 11:
            return None
        
        # Base: CPF + 0001 (filial padrão MEI)
        base = cpf + "0001"
        
        # Calcular primeiro dígito verificador
        pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma1 = sum(int(base[i]) * pesos1[i] for i in range(12))
        resto1 = soma1 % 11
        dv1 = 0 if resto1 < 2 else 11 - resto1
        
        # Calcular segundo dígito verificador
        base_dv1 = base + str(dv1)
        pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma2 = sum(int(base_dv1[i]) * pesos2[i] for i in range(13))
        resto2 = soma2 % 11
        dv2 = 0 if resto2 < 2 else 11 - resto2
        
        return base + str(dv1) + str(dv2)
    
    def _limpar_cpf(self, cpf: str) -> str:
        """Remove formatação do CPF"""
        return "".join(c for c in cpf if c.isdigit())
    
    def _validar_cpf(self, cpf: str) -> bool:
        """Validação básica de CPF"""
        if len(cpf) != 11:
            return False
        if cpf == cpf[0] * 11:  # Todos dígitos iguais
            return False
        return True
    
    def _cache_expirado(self, cache: Dict) -> bool:
        """Verifica se o cache expirou"""
        cache_valido_ate = cache.get("cache_valido_ate")
        if not cache_valido_ate:
            return True
        
        if isinstance(cache_valido_ate, str):
            cache_valido_ate = datetime.fromisoformat(cache_valido_ate.replace("Z", "+00:00"))
        
        return datetime.utcnow() > cache_valido_ate
    
    # =========================================================================
    # CACHE SQLITE
    # =========================================================================
    
    def _buscar_cache(self, cpf: str) -> Optional[Dict]:
        """Busca dados no cache SQLite"""
        try:
            row = self.db.query(models.CPFConsultaExtra).filter(
                models.CPFConsultaExtra.cpf == cpf
            ).first()
            if not row:
                return None
            result = {"cpf": row.cpf}
            if row.caepf:
                result["caepf"] = _json.loads(row.caepf)
            if row.simples_nacional:
                result["simples_nacional"] = _json.loads(row.simples_nacional)
            if row.cache_valido_ate:
                result["cache_valido_ate"] = row.cache_valido_ate
            return result
        except Exception as e:
            logger.error(f"Erro ao buscar cache: {e}")
            return None
    
    def _salvar_cache(self, cpf: str, dados: Dict):
        """Salva dados no cache SQLite"""
        try:
            existing = self.db.query(models.CPFConsultaExtra).filter(
                models.CPFConsultaExtra.cpf == cpf
            ).first()
            if existing:
                if dados.get("caepf"):
                    existing.caepf = _json.dumps(dados["caepf"])
                if dados.get("simples_nacional"):
                    existing.simples_nacional = _json.dumps(dados["simples_nacional"])
                existing.consultado_em = dados.get("updated_at", datetime.utcnow())
                existing.cache_valido_ate = dados.get("cache_valido_ate")
            else:
                new_row = models.CPFConsultaExtra(
                    cpf=cpf,
                    caepf=_json.dumps(dados["caepf"]) if dados.get("caepf") else None,
                    simples_nacional=_json.dumps(dados["simples_nacional"]) if dados.get("simples_nacional") else None,
                    consultado_em=dados.get("created_at", datetime.utcnow()),
                    cache_valido_ate=dados.get("cache_valido_ate")
                )
                self.db.add(new_row)
            self.db.commit()
            logger.info(f"Cache salvo para CPF {cpf[:3]}***")
        except Exception as e:
            logger.error(f"Erro ao salvar cache: {e}")
    
    async def limpar_cache_cpf(self, cpf: str) -> bool:
        """Remove cache de um CPF especifico"""
        try:
            cpf_limpo = self._limpar_cpf(cpf)
            deleted = self.db.query(models.CPFConsultaExtra).filter(
                models.CPFConsultaExtra.cpf == cpf_limpo
            ).delete()
            self.db.commit()
            return deleted > 0
        except Exception as e:
            logger.error(f"Erro ao limpar cache: {e}")
            return False


# =========================================================================
# FACTORY FUNCTION
# =========================================================================

async def get_caepf_simples_service(db) -> CAEPFSimplesService:
    """
    Factory para criar instância do serviço.
    Use como dependency injection no FastAPI.
    """
    environment = os.getenv("SERPRO_ENVIRONMENT", "production")
    return CAEPFSimplesService(db, environment=environment)
