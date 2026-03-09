"""
Módulo de cálculo de correção monetária (SELIC e Multa)
para tributos do eSocial S-2500/S-2501

Autor: Sistema eSocial
Data: 03/02/2026
"""

from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from typing import Dict, Optional
from sqlalchemy.orm import Session


def calcular_dctfweb(
    valor_principal: Decimal,
    data_competencia: date,
    data_pagamento: date,
    session: Session,
    aplicar_multa: bool = False
) -> Dict:
    """
    Calcula juros SELIC e multa de mora conforme regras DCTFWeb/eSocial
    
    Regras aplicadas:
    - Vencimento: Dia 20 do mês seguinte à competência
    - Juros: Taxa SELIC acumulada mês a mês (juros compostos)
    - Multa de Mora: 0,33% ao dia, limitada a 20% (conforme Res. CGSN 140/2018)
    - Multa é calculada mas NÃO incluída no total até orientação legal
    
    Args:
        valor_principal: Valor base do tributo
        data_competencia: Data de competência do período (ex: 2017-10-01)
        data_pagamento: Data efetiva do pagamento
        session: Sessão SQLAlchemy para buscar taxas SELIC
        aplicar_multa: Se True, inclui multa no total (padrão: False)
    
    Returns:
        {
            "principal": Decimal,           # Valor original
            "juros": Decimal,              # Juros SELIC calculados
            "multa": Decimal,              # Multa de mora (calculada mas não aplicada)
            "total": Decimal,              # Principal + Juros (+ Multa se aplicar_multa=True)
            "percentual_selic": float,     # % total de SELIC acumulado
            "dias_atraso": int,            # Dias entre vencimento e pagamento
            "multa_percentual": float,     # % de multa (0.33% * dias, máx 20%)
            "vencimento_original": date    # Data de vencimento calculada
        }
    
    Exemplo:
        >>> calcular_dctfweb(
        ...     Decimal("13.64"),
        ...     date(2017, 10, 1),
        ...     date(2026, 2, 15),
        ...     session
        ... )
        {
            "principal": Decimal("13.64"),
            "juros": Decimal("9.50"),
            "multa": Decimal("2.73"),
            "total": Decimal("23.14"),
            "percentual_selic": 69.60,
            "dias_atraso": 3039,
            "multa_percentual": 20.00,
            "vencimento_original": date(2017, 11, 20)
        }
    """
    from models import TaxaSelicHistorico
    
    # Validações
    if valor_principal <= 0:
        raise ValueError("Valor principal deve ser maior que zero")
    
    if data_pagamento < data_competencia:
        raise ValueError("Data de pagamento não pode ser anterior à competência")
    
    # Calcular data de vencimento: dia 20 do mês seguinte
    data_vencimento = (data_competencia + relativedelta(months=1)).replace(day=20)
    
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"📅 [VENCIMENTO] Competência: {data_competencia.strftime('%m/%Y')}, Vencimento: {data_vencimento.strftime('%d/%m/%Y')}")
    
    # Se pagou antes do vencimento, não há correção
    if data_pagamento <= data_vencimento:
        return {
            "principal": valor_principal,
            "juros": Decimal("0.00"),
            "multa": Decimal("0.00"),
            "total": valor_principal,
            "percentual_selic": 0.0,
            "dias_atraso": 0,
            "multa_percentual": 0.0,
            "vencimento_original": data_vencimento
        }
    
    # Calcular dias de atraso
    dias_atraso = (data_pagamento - data_vencimento).days
    
    # Calcular multa de mora: 0.33% ao dia, máximo 20%
    multa_percentual = min(Decimal("0.0033") * dias_atraso, Decimal("0.20"))
    valor_multa = (valor_principal * multa_percentual).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    
    # ⚠️ MULTIPLICADOR TEMPORÁRIO: Zerar multa até orientação legal definitiva
    # Para reativar: remover a linha abaixo (multiplicador * 0)
    valor_multa = valor_multa * Decimal("0")  # TEMPORÁRIO: Multa zerada
    
    # Calcular juros SELIC acumulados
    # Primeiro mês de juros é o mês DA COMPETÊNCIA (conforme regras da RFB)
    mes_inicial = data_competencia.replace(day=1)  # Primeiro dia do mês da competência
    
    # Último mês de juros é o mês ANTERIOR ao pagamento
    # (porque a taxa SELIC do mês do pagamento só é divulgada após o mês fechar)
    mes_final = (data_pagamento.replace(day=1) - relativedelta(months=1))
    
    # Buscar taxas SELIC históricas e calcular com JUROS SIMPLES (soma)
    mes_atual = mes_inicial
    
    import logging
    logger = logging.getLogger(__name__)
    
    # DEBUG APENAS para competência 10/2017
    debug_ativo = (data_competencia.month == 10 and data_competencia.year == 2017)
    
    if debug_ativo:
        logger.info(f"🔍 [SELIC DEBUG 10/2017] Competência: {data_competencia.strftime('%m/%Y')}, Vencimento: {data_vencimento.strftime('%d/%m/%Y')}, Pagamento: {data_pagamento.strftime('%d/%m/%Y')}")
        logger.info(f"🔍 [SELIC DEBUG 10/2017] Valor Principal: R$ {valor_principal}")
        logger.info(f"🔍 [SELIC DEBUG 10/2017] Calculando de {mes_inicial.strftime('%m/%Y')} até {mes_final.strftime('%m/%Y')}")
    
    taxas_aplicadas = []
    meses_calculados = 0
    soma_taxas_selic = Decimal("0.0")  # Juros simples: soma das taxas
    
    # OTIMIZADO: Buscar todas as taxas SELIC do período em uma única query
    taxas_db = session.query(TaxaSelicHistorico).filter(
        TaxaSelicHistorico.mes_ano >= mes_inicial,
        TaxaSelicHistorico.mes_ano <= mes_final
    ).all()
    taxas_dict = {t.mes_ano: t.taxa_mensal for t in taxas_db}
    
    while mes_atual <= mes_final:
        # Lookup O(1) no dicionário em vez de query SQL por mês
        taxa_mensal_raw = taxas_dict.get(mes_atual)
        
        if taxa_mensal_raw is None:
            # Se não encontrar taxa, alertar mas continuar com taxa 0
            if debug_ativo:
                logger.warning(f"⚠️  Taxa SELIC não encontrada para {mes_atual.strftime('%m/%Y')}")
            taxa_mensal = Decimal("0.0")
        else:
            # Taxa já vem em decimal (ex: 0.010083 = 1,0083%)
            # RFB trunca em 4 casas decimais (não arredonda!)
            taxa_mensal = taxa_mensal_raw.quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
        
        # RFB usa JUROS SIMPLES: soma das taxas mensais (não compostos!)
        soma_taxas_selic += taxa_mensal
        
        meses_calculados += 1
        taxas_aplicadas.append(f"{mes_atual.strftime('%m/%Y')}={float(taxa_mensal * 100):.4f}%")        
        if debug_ativo and (meses_calculados <= 5 or meses_calculados >= (meses_calculados - 2)):

            logger.info(f"  Mês {meses_calculados}: {mes_atual.strftime('%m/%Y')}: taxa={float(taxa_mensal * 100):.4f}%, soma acumulada={float(soma_taxas_selic * 100):.2f}%")
        
        # Avançar para próximo mês
        mes_atual += relativedelta(months=1)
    
    # Calcular fator com juros simples
    fator_acumulado = Decimal("1.0") + soma_taxas_selic
    
    # REGRA DA RECEITA FEDERAL: Adicionar 1% fixo no mês do pagamento
    # Fonte: Lei nº 9.250/95, art. 39, §4º
    # Também é soma (juros simples), não multiplicação!
    fator_acumulado = Decimal("1.0") + soma_taxas_selic + Decimal("0.01")
    
    if debug_ativo:
        percentual_calculado = float((fator_acumulado - Decimal('1.0')) * 100)
        valor_juros_calculado = float(valor_principal * (fator_acumulado - Decimal('1.0')))
        percentual_selic_puro = float(soma_taxas_selic * 100)
        logger.info(f"📊 [SELIC ACUMULADA - JUROS SIMPLES] {meses_calculados} meses: {percentual_selic_puro:.2f}%")
        logger.info(f"➕ [1% MÊS PAGAMENTO] Adicional fixo conforme Lei 9.250/95")
        logger.info(f"✅ [RESULTADO 10/2017] Meses: {meses_calculados} + 1% fixo, Fator: {float(fator_acumulado):.6f}, SELIC: {percentual_calculado:.2f}%")
        logger.info(f"✅ [RESULTADO 10/2017] Valor Principal: R$ {float(valor_principal):.2f}, Juros: R$ {valor_juros_calculado:.2f}, Total: R$ {float(valor_principal) + valor_juros_calculado:.2f}")
    
    # Calcular percentual total de SELIC (já inclui o 1% adicional)
    percentual_selic = (fator_acumulado - Decimal("1.0")) * Decimal("100")
    
    # Calcular valor dos juros
    valor_juros = (valor_principal * (fator_acumulado - Decimal("1.0"))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    
    # Calcular total
    if aplicar_multa:
        valor_total = valor_principal + valor_juros + valor_multa
    else:
        valor_total = valor_principal + valor_juros
    
    return {
        "principal": valor_principal,
        "juros": valor_juros,
        "multa": valor_multa,
        "total": valor_total,
        "percentual_selic": float(percentual_selic),
        "dias_atraso": dias_atraso,
        "multa_percentual": float(multa_percentual * Decimal("100")),
        "vencimento_original": data_vencimento
    }


def formatar_valor_monetario(valor: Decimal) -> str:
    """
    Formata valor Decimal para string monetária brasileira
    
    Args:
        valor: Valor a formatar
    
    Returns:
        String formatada (ex: "1.234,56")
    """
    valor_str = f"{valor:,.2f}"
    return valor_str.replace(",", "X").replace(".", ",").replace("X", ".")


def validar_dados_calculo(
    valor: Decimal,
    competencia: date,
    pagamento: date
) -> tuple[bool, Optional[str]]:
    """
    Valida dados antes de calcular correção
    
    Returns:
        (valido: bool, mensagem_erro: Optional[str])
    """
    if valor <= 0:
        return False, "Valor deve ser maior que zero"
    
    if pagamento < competencia:
        return False, "Data de pagamento não pode ser anterior à competência"
    
    # Validar período não é muito antigo (máx 15 anos)
    anos = (pagamento - competencia).days / 365
    if anos > 15:
        return False, f"Período muito longo ({anos:.1f} anos). Validar dados."
    
    return True, None
