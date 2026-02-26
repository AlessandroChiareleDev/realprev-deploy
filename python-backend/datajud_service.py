"""
Serviço de consulta à API Pública do Datajud (CNJ)
Consulta processos trabalhistas por número CNJ e retorna dados para S-2500 Step 3.

API Docs: https://datajud-wiki.cnj.jus.br/api-publica/
Chave pública: https://datajud-wiki.cnj.jus.br/api-publica/acesso
"""

import logging
import requests

logger = logging.getLogger(__name__)

# ─── Configuração da API Datajud ───────────────────────────────────────────────
DATAJUD_BASE_URL = "https://api-publica.datajud.cnj.jus.br"
DATAJUD_API_KEY = "cDZHYzlZa0JadVREZDJCendQbXY6SkJlTzNjLV9TRENyQk1RdnFKZGRQdw=="
DATAJUD_TIMEOUT = 30  # segundos

# ─── Mapeamento código IBGE (2 primeiros dígitos) → UF ────────────────────────
IBGE_UF = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA",
    "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
    "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE",
    "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT",
    "52": "GO", "53": "DF"
}

# ─── Mapeamento TRT → UF principal (fallback se IBGE não resolver) ─────────────
TRT_UF_PRINCIPAL = {
    "01": "RJ", "02": "SP", "03": "MG", "04": "RS", "05": "BA",
    "06": "PE", "07": "CE", "08": "PA", "09": "PR", "10": "DF",
    "11": "AM", "12": "SC", "13": "PB", "14": "RO", "15": "SP",
    "16": "MA", "17": "ES", "18": "GO", "19": "AL", "20": "SE",
    "21": "RN", "22": "PI", "23": "MT", "24": "MS"
}


# ─── Códigos de movimentos CNJ relevantes para datas de decisão ──────────────
# Mapeamento: código CNJ → rótulo amigável para exibição
CODIGOS_DECISAO = {
    # Sentenças (decisões de mérito)
    221: "Procedência em Parte",
    212: "Procedência",
    220: "Improcedência",
    198: "Condenação",
    # Acordos
    385: "Acordo / Conciliação",
    # Decisões gerais
    22: "Decisão",
    12164: "Outras Decisões",
    # Trânsito em julgado
    848: "Trânsito em Julgado",
    # Homologação
    237: "Homologação",
    11009: "Homologação de Transação / Acordo",
    # Julgamento
    3: "Julgamento",
    442: "Julgamento do Mérito",
    # Liquidação
    11384: "Liquidação Iniciada",
    # Embargos
    871: "Acolhimento de Embargos de Declaração",
    # Arquivamento definitivo
    246: "Arquivamento Definitivo"
}


def ibge_to_uf(codigo_ibge) -> str:
    """Extrai UF dos 2 primeiros dígitos do código IBGE do município."""
    if not codigo_ibge:
        return ""
    codigo_str = str(codigo_ibge)
    return IBGE_UF.get(codigo_str[:2], "")


def parsear_cnj(numero_processo: str) -> dict:
    """
    Parseia número de processo no formato CNJ.
    
    Formato: NNNNNNN-DD.AAAA.J.TT.OOOO  (com formatação)
          ou NNNNNNNNDDAAAAJTTOOOO       (20 dígitos sem formatação)
    
    Retorna dict com: sequencial, digito, ano, justica, trt, vara
    """
    # Remove formatação
    digitos = numero_processo.replace("-", "").replace(".", "").strip()
    
    if len(digitos) != 20:
        raise ValueError(f"Número do processo deve ter 20 dígitos, recebeu {len(digitos)}: {digitos}")
    
    if not digitos.isdigit():
        raise ValueError(f"Número do processo deve conter apenas dígitos: {digitos}")
    
    return {
        "sequencial": digitos[0:7],    # NNNNNNN
        "digito": digitos[7:9],        # DD
        "ano": digitos[9:13],          # AAAA
        "justica": digitos[13],        # J (5 = Trabalho)
        "trt": digitos[14:16],         # TT (região do TRT)
        "vara": digitos[16:20],        # OOOO (código da vara/unidade)
        "numero_limpo": digitos
    }


def consultar_processo(numero_processo: str) -> dict:
    """
    Consulta um processo trabalhista na API Pública do Datajud (CNJ).
    
    Args:
        numero_processo: Número do processo no formato CNJ (com ou sem formatação)
        
    Returns:
        dict com dados mapeados para S-2500 ou None se não encontrado
        
    Raises:
        ValueError: Se número inválido ou não é da Justiça do Trabalho
        requests.RequestException: Se erro na comunicação com API
    """
    # 1. Parsear número CNJ
    cnj = parsear_cnj(numero_processo)
    
    # 2. Validar que é Justiça do Trabalho (J=5)
    if cnj["justica"] != "5":
        raise ValueError(
            f"Processo não é da Justiça do Trabalho. "
            f"Código da justiça: {cnj['justica']} (esperado: 5)"
        )
    
    # 3. Validar região do TRT (01-24)
    trt_num = int(cnj["trt"])
    if trt_num < 1 or trt_num > 24:
        raise ValueError(f"Região do TRT inválida: {cnj['trt']} (esperado: 01-24)")
    
    # 4. Montar endpoint
    endpoint = f"{DATAJUD_BASE_URL}/api_publica_trt{trt_num}/_search"
    
    logger.info(f"Consultando processo {cnj['numero_limpo']} no TRT{trt_num} → {endpoint}")
    
    # 5. Fazer request
    headers = {
        "Authorization": f"APIKey {DATAJUD_API_KEY}",
        "Content-Type": "application/json"
    }
    
    body = {
        "query": {
            "match": {
                "numeroProcesso": cnj["numero_limpo"]
            }
        }
    }
    
    response = requests.post(endpoint, headers=headers, json=body, timeout=DATAJUD_TIMEOUT)
    response.raise_for_status()
    
    data = response.json()
    
    # 6. Verificar se encontrou resultados
    hits = data.get("hits", {}).get("hits", [])
    
    if not hits:
        logger.warning(f"Processo {cnj['numero_limpo']} não encontrado no Datajud")
        return None
    
    # 7. Pegar o primeiro resultado (mais relevante)
    processo = hits[0].get("_source", {})
    
    # 8. Extrair dados do órgão julgador
    orgao = processo.get("orgaoJulgador", {})
    codigo_ibge = orgao.get("codigoMunicipioIBGE")
    nome_vara = orgao.get("nome", "")
    
    # 9. Determinar UF
    uf = ibge_to_uf(codigo_ibge)
    if not uf:
        # Fallback: usar TRT → UF principal
        uf = TRT_UF_PRINCIPAL.get(cnj["trt"], "")
        logger.warning(f"UF não determinada pelo IBGE ({codigo_ibge}), usando fallback TRT{cnj['trt']} → {uf}")
    
    # 10. Formatar código do município (7 dígitos para eSocial)
    cod_munic = ""
    if codigo_ibge:
        cod_munic = str(codigo_ibge).zfill(7)
    
    # 11. Formatar idVara (1-4 dígitos, sem zeros à esquerda do CNJ)
    # Usamos o OOOO do número CNJ que já é o código da vara
    id_vara = cnj["vara"].lstrip("0") or "0"
    
    # 12. Formatar data de ajuizamento para exibição
    data_ajuiz_raw = processo.get("dataAjuizamento", "")
    data_ajuizamento = ""
    if data_ajuiz_raw:
        # Pode vir como "20260121000000" ou "2026-01-21T00:00:00.000Z"
        clean = data_ajuiz_raw.replace("-", "").replace("T", "").replace(":", "").replace("Z", "").replace(".", "")
        if len(clean) >= 8:
            data_ajuizamento = f"{clean[6:8]}/{clean[4:6]}/{clean[0:4]}"
    
    # 13. Extrair datas de decisão/sentença dos movimentos
    movimentos = processo.get("movimentos", [])
    datas_decisao = []
    
    for mov in movimentos:
        codigo_mov = mov.get("codigo")
        if codigo_mov in CODIGOS_DECISAO:
            data_hora = mov.get("dataHora", "")
            if data_hora:
                # Formatar data ISO para dd/mm/yyyy
                try:
                    clean = data_hora.replace("-", "").replace("T", " ").split(" ")[0]
                    if len(clean) >= 8:
                        data_fmt = f"{clean[6:8]}/{clean[4:6]}/{clean[0:4]}"
                    else:
                        data_fmt = data_hora[:10]
                except Exception:
                    data_fmt = data_hora[:10]
                
                # Formato YYYY-MM-DD para o campo do formulário
                try:
                    data_valor = f"{clean[0:4]}-{clean[4:6]}-{clean[6:8]}"
                except Exception:
                    data_valor = ""
                
                datas_decisao.append({
                    "codigo": codigo_mov,
                    "tipo": CODIGOS_DECISAO[codigo_mov],
                    "data": data_fmt,
                    "dataValor": data_valor,  # YYYY-MM-DD para input date
                    "dataHoraOriginal": data_hora
                })
    
    # Ordenar: sentenças de mérito primeiro, depois trânsito, depois outras
    prioridade = {
        212: 1, 221: 1, 220: 1, 198: 1,   # Sentenças de mérito
        385: 2, 11009: 2, 237: 2,            # Acordos/Homologação
        3: 3, 442: 3,                        # Julgamentos
        848: 4,                               # Trânsito em julgado
        11384: 5,                             # Liquidação
        12164: 6,                             # Outras decisões
        22: 6, 871: 7, 246: 8                # Embargos, arquivamento
    }
    datas_decisao.sort(key=lambda x: (prioridade.get(x["codigo"], 99), x["dataHoraOriginal"]))
    
    logger.info(f"Datas de decisão encontradas: {len(datas_decisao)}")
    for dd in datas_decisao:
        logger.info(f"  → [{dd['codigo']}] {dd['tipo']} em {dd['data']}")
    
    # 14. Montar resposta
    resultado = {
        # Campos S-2500 (auto-preenchimento)
        "ufVara": uf,
        "codMunic": cod_munic,
        "idVara": id_vara.zfill(4),  # Padronizar com 4 dígitos
        
        # Datas de decisão extraídas dos movimentos
        "datasDecisao": datas_decisao,
        
        # Dados informativos extras
        "nomeVara": nome_vara,
        "classeProcessual": processo.get("classe", {}).get("nome", ""),
        "classeCodigoCNJ": processo.get("classe", {}).get("codigo", ""),
        "assuntos": [a.get("nome", "") for a in processo.get("assuntos", [])],
        "dataAjuizamento": data_ajuizamento,
        "grau": processo.get("grau", ""),
        "formato": processo.get("formato", {}).get("nome", ""),
        "tribunal": processo.get("tribunal", ""),
        "sistema": processo.get("sistema", {}).get("nome", ""),
        "nivelSigilo": processo.get("nivelSigilo", 0),
        
        # Metadados
        "numeroCNJ": cnj["numero_limpo"],
        "trtRegiao": trt_num
    }
    
    logger.info(
        f"Processo encontrado: {nome_vara} | {uf} | Município IBGE: {cod_munic} | "
        f"Vara: {id_vara} | Classe: {resultado['classeProcessual']}"
    )
    
    return resultado
