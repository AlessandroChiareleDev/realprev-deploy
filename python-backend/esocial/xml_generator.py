"""
Gerador de XML para eventos eSocial S-2501
Informações de Tributos Decorrentes de Processo Trabalhista
"""

from datetime import datetime
from decimal import Decimal
from lxml import etree
from sqlalchemy.orm import Session
import logging
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models


def format_cpf(cpf: str) -> str:
    """Remove formatação do CPF, mantendo apenas números"""
    return ''.join(filter(str.isdigit, cpf))


def format_cnpj(cnpj: str) -> str:
    """Remove formatação do CNPJ e completa de 8 para 14 dígitos se necessário"""
    cnpj_numeros = ''.join(filter(str.isdigit, cnpj))
    
    # Auto-complete: 8 dígitos → 14 dígitos (adiciona 000136)
    if len(cnpj_numeros) == 8:
        cnpj_numeros = cnpj_numeros + "000136"
        print(f"🔧 CNPJ auto-completado de 8 para 14 dígitos: {cnpj_numeros}")
    
    return cnpj_numeros


def format_cnpj_raiz(cnpj: str) -> str:
    """Retorna apenas os primeiros 8 dígitos do CNPJ (raiz)"""
    cnpj_numeros = ''.join(filter(str.isdigit, cnpj))
    return cnpj_numeros[:8] if len(cnpj_numeros) >= 8 else cnpj_numeros


def _clean_decimal_string(value):
    """Limpa string de valor monetário e retorna float ou None.
    Aceita formatos: '277.97' (americano), '1.234,56' (brasileiro), '1234.56', 'R$ 1.234,56'
    """
    if not value or not isinstance(value, str):
        return None
    cleaned = value.strip().replace('R$', '').replace(' ', '')
    if not cleaned:
        return None
    
    # Detectar formato brasileiro (vírgula como decimal): 1.234,56 ou 277,97
    if ',' in cleaned:
        # Formato brasileiro: remover pontos de milhar, trocar vírgula por ponto
        cleaned = cleaned.replace('.', '').replace(',', '.')
    # Se não tem vírgula, o ponto É decimal (formato americano): 277.97, 1234.56
    # NÃO remover o ponto!
    
    try:
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def format_decimal(value, decimals=2) -> str:
    """Formata valor decimal para string com casas decimais (retorna '0.00' se vazio - para S-2501)"""
    if value is None:
        return "0.00"
    if isinstance(value, (int, float, Decimal)):
        return f"{float(value):.{decimals}f}"
    if isinstance(value, str):
        num = _clean_decimal_string(value)
        if num is None:
            return "0.00"
        return f"{num:.{decimals}f}"
    return str(value)


def format_decimal_optional(value, decimals=2):
    """Formata valor decimal. Retorna None se vazio/zero (para campos opcionais do S-2500)."""
    if value is None:
        return None
    if isinstance(value, str):
        num = _clean_decimal_string(value)
        if num is None or num == 0:
            return None
        return f"{num:.{decimals}f}"
    if isinstance(value, (int, float, Decimal)):
        if float(value) == 0:
            return None
        return f"{float(value):.{decimals}f}"
    return None


def format_data(data_str: str) -> str:
    """
    Formata data para o padrão eSocial YYYY-MM-DD
    Aceita formatos: DDMMYYYY, YYYYMMDD, DD/MM/YYYY, YYYY-MM-DD, etc.
    """
    if not data_str:
        return ""
    
    # Se já tem hífen no formato correto, retornar
    if '-' in data_str and len(data_str) == 10:
        return data_str
    
    # Remover caracteres não numéricos
    data_limpa = ''.join(filter(str.isdigit, data_str))
    
    # Se tem 8 dígitos, verificar formato
    if len(data_limpa) == 8:
        # Detectar se é YYYYMMDD (ano começa com 19 ou 20) ou DDMMYYYY
        primeiros_dois = data_limpa[0:2]
        
        # Se começa com 19 ou 20, é YYYYMMDD
        if primeiros_dois in ['19', '20']:
            ano = data_limpa[0:4]
            mes = data_limpa[4:6]
            dia = data_limpa[6:8]
        else:
            # Formato DDMMYYYY
            dia = data_limpa[0:2]
            mes = data_limpa[2:4]
            ano = data_limpa[4:8]
        
        return f"{ano}-{mes}-{dia}"
    
    return data_str


def format_periodo(periodo_str: str) -> str:
    """
    Formata período para o padrão eSocial YYYY-MM
    Aceita formatos: MM/YYYY, YYYY-MM, etc.
    """
    if not periodo_str:
        return ""
    
    # Se já está no formato YYYY-MM
    if len(periodo_str) == 7 and '-' in periodo_str:
        return periodo_str
    
    # Se está no formato MM/YYYY
    if '/' in periodo_str:
        parts = periodo_str.split('/')
        if len(parts) == 2:
            mes, ano = parts
            return f"{ano}-{mes.zfill(2)}"
    
    return periodo_str


def format_tpcr_s2501(tpCR: int) -> str:
    """
    Formata código de receita para string de 6 dígitos conforme Tabela 29 do eSocial.
    
    O atributo tpCR deve ter exatamente 6 dígitos conforme XSD:
    <xs:pattern value="\\d{6}" />
    
    Referência: Tabela 29 - Código de Receita - CR
    Validação: Deve ser um código válido e existente na Tabela 29.
    
    Args:
        tpCR: Código de receita (integer)
        
    Returns:
        String com 6 dígitos (ex: '108251')
    """
    # Converter para string e garantir 6 dígitos com zeros à esquerda se necessário
    return str(tpCR).zfill(6)


def _add_info_rra(info_cr_irrf_elem, cr_irrf):
    """Adiciona elemento infoRRA ao XML"""
    if cr_irrf.infoRRA:
        info_rra = cr_irrf.infoRRA
        info_rra_elem = etree.SubElement(info_cr_irrf_elem, "infoRRA")
        
        if info_rra.descRRA:
            info_rra_elem.set("descRRA", str(info_rra.descRRA))
        if info_rra.qtdMesesRRA is not None:
            info_rra_elem.set("qtdMesesRRA", str(info_rra.qtdMesesRRA))
        
        # despProcJud
        if info_rra.despProcJud:
            desp_proc = info_rra.despProcJud
            desp_proc_elem = etree.SubElement(info_rra_elem, "despProcJud")
            
            if desp_proc.vlrDespAdvogados is not None:
                desp_proc_elem.set("vlrDespAdvogados", format_decimal(desp_proc.vlrDespAdvogados))
            if desp_proc.vlrDespCustas is not None:
                desp_proc_elem.set("vlrDespCustas", format_decimal(desp_proc.vlrDespCustas))
        
        # ideAdv
        if info_rra.ideAdv and info_rra.despProcJud and info_rra.despProcJud.vlrDespAdvogados:
            if float(info_rra.despProcJud.vlrDespAdvogados) > 0:
                for adv in info_rra.ideAdv:
                    ide_adv_elem = etree.SubElement(info_rra_elem, "ideAdv")
                    
                    if adv.tplnsc is not None:
                        ide_adv_elem.set("tpInsc", str(adv.tplnsc))
                    if adv.nrlnsc:
                        ide_adv_elem.set("nrInsc", format_cpf(adv.nrlnsc))
                    if adv.vlrAdv is not None:
                        ide_adv_elem.set("vlrAdv", format_decimal(adv.vlrAdv))


def _add_ded_depen(info_cr_irrf_elem, cr_irrf):
    """Adiciona elemento dedDepen ao XML"""
    if cr_irrf.dedDepen:
        ded_depen = cr_irrf.dedDepen
        ded_depen_elem = etree.SubElement(info_cr_irrf_elem, "dedDepen")
        
        if ded_depen.tpRend is not None:
            ded_depen_elem.set("tpRend", str(ded_depen.tpRend))
        if ded_depen.cpfDep:
            ded_depen_elem.set("cpfDep", format_cpf(ded_depen.cpfDep))
        if ded_depen.vlrDeducao is not None:
            ded_depen_elem.set("vlrDeducao", format_decimal(ded_depen.vlrDeducao))


def _add_pen_alim(info_cr_irrf_elem, cr_irrf):
    """Adiciona elemento penAlim ao XML"""
    if cr_irrf.penAlim:
        pen_alim = cr_irrf.penAlim
        pen_alim_elem = etree.SubElement(info_cr_irrf_elem, "penAlim")
        
        if pen_alim.tpRend is not None:
            pen_alim_elem.set("tpRend", str(pen_alim.tpRend))
        if pen_alim.cpfDep:
            pen_alim_elem.set("cpfDep", format_cpf(pen_alim.cpfDep))
        if pen_alim.vlrPensao is not None:
            pen_alim_elem.set("vlrPensao", format_decimal(pen_alim.vlrPensao))


def _add_info_proc_ret(info_cr_irrf_elem, cr_irrf):
    """Adiciona elemento infoProcRet e infoValores ao XML"""
    if cr_irrf.infoProcRet:
        info_proc_ret = cr_irrf.infoProcRet
        info_proc_ret_elem = etree.SubElement(info_cr_irrf_elem, "infoProcRet")
        
        if info_proc_ret.tpProcRet is not None:
            info_proc_ret_elem.set("tpProcRet", str(info_proc_ret.tpProcRet))
        if info_proc_ret.nrProcRet:
            info_proc_ret_elem.set("nrProcRet", str(info_proc_ret.nrProcRet))
        if info_proc_ret.codSusp:
            info_proc_ret_elem.set("codSusp", str(info_proc_ret.codSusp))
        
        # infoValores
        if info_proc_ret.infoValores:
            info_valores = info_proc_ret.infoValores
            info_valores_elem = etree.SubElement(info_proc_ret_elem, "infoValores")
            
            if info_valores.indApuracao is not None:
                info_valores_elem.set("indApuracao", str(info_valores.indApuracao))
            if info_valores.vlrNRetido is not None:
                info_valores_elem.set("vlrNRetido", format_decimal(info_valores.vlrNRetido))
            if info_valores.vlrDepJud is not None:
                info_valores_elem.set("vlrDepJud", format_decimal(info_valores.vlrDepJud))
            if info_valores.vlrCmpAnoCal is not None:
                info_valores_elem.set("vlrCmpAnoCal", format_decimal(info_valores.vlrCmpAnoCal))
            if info_valores.vlrCmpAnoAnt is not None:
                info_valores_elem.set("vlrCmpAnoAnt", format_decimal(info_valores.vlrCmpAnoAnt))
            if info_valores.vlrRendSusp is not None:
                info_valores_elem.set("vlrRendSusp", format_decimal(info_valores.vlrRendSusp))
            
            # dedSusp
            if info_valores.dedSusp:
                for ded_susp in info_valores.dedSusp:
                    ded_susp_elem = etree.SubElement(info_valores_elem, "dedSusp")
                    
                    if ded_susp.indTpDeducao is not None:
                        ded_susp_elem.set("indTpDeducao", str(ded_susp.indTpDeducao))
                    if ded_susp.vlrDedSusp is not None:
                        ded_susp_elem.set("vlrDedSusp", format_decimal(ded_susp.vlrDedSusp))
                    
                    # benefPen
                    if ded_susp.benefPen:
                        for benef_pen in ded_susp.benefPen:
                            benef_pen_elem = etree.SubElement(ded_susp_elem, "benefPen")
                            
                            if benef_pen.cpfDep:
                                benef_pen_elem.set("cpfDep", format_cpf(benef_pen.cpfDep))
                            if benef_pen.vlrDepenSusp is not None:
                                benef_pen_elem.set("vlrDepenSusp", format_decimal(benef_pen.vlrDepenSusp))


def generate_s2501_xml(
    cpf_trab: str, 
    processo: str, 
    db: Session, 
    ind_retif: str = "1", 
    nr_recibo: str = "", 
    nro_parcela: int = None,
    ide_transmissor: dict = None
) -> tuple[str, dict]:
    """
    Gera XML S-2501 a partir dos dados do banco de dados
    
    REGRAS DE PARCELAMENTO:
    - Se has_installment=True, usa tabelas info_crirfs_p e info_irs_p
    - Se has_installment=False, usa tabelas info_crirfs e info_irs
    - Cada parcela gera um XML separado por período de pagamento
    - A partir da 2ª parcela, só inclui: ideEmpregador, ideProc, ideTrab
    - Os demais grupos (calcTrib, infoCRIRRF, infoIRComplem) só aparecem na 1ª parcela
    
    Args:
        cpf_trab: CPF do trabalhador
        processo: Número do processo
        db: Sessão do banco de dados
        ind_retif: Indicador de retificação (1=Original, 2=Retificação)
        nr_recibo: Número do recibo do envio anterior (obrigatório quando ind_retif=2)
        nro_parcela: Número da parcela (se None, gera XML sem parcelamento ou 1ª parcela)
        ide_transmissor: Dicionário com tpInsc e nrInsc do transmissor (opcional)
        
    Returns:
        tuple: (xml_string, dados_dict) - XML gerado e dicionário com dados usados
    """
    # Importar aqui para evitar dependência circular
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import ESOCIAL_TP_AMB
    
    # Buscar dados do trabalhador
    trabalhador = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not trabalhador:
        raise ValueError(f"Trabalhador com CPF {cpf_trab} não encontrado")
    
    # Buscar dados do empregador vinculado ao trabalhador/processo
    empregador = None
    
    # 1) Via company_id do trabalhador (mais confiável)
    if trabalhador.company_id:
        empregador = db.query(models.IdeEmpregador).filter(
            models.IdeEmpregador.id == trabalhador.company_id
        ).first()
        if empregador:
            logging.info(f"[S2501 XML] Empregador via trabalhador.company_id={trabalhador.company_id}: nrInsc={empregador.nrinsc}")
    
    # 2) Via EvtContProc → ideEmpregador
    if not empregador:
        evt_proc = db.query(models.EvtContProc).filter(
            models.EvtContProc.nrProcTrab == processo
        ).first()
        if evt_proc and evt_proc.ide_empregador_id:
            empregador = db.query(models.IdeEmpregador).filter(
                models.IdeEmpregador.id == evt_proc.ide_empregador_id
            ).first()
            if empregador:
                logging.info(f"[S2501 XML] Empregador via EvtContProc.ide_empregador_id={evt_proc.ide_empregador_id}: nrInsc={empregador.nrinsc}")
    
    # 3) Fallback: primeiro empregador (legado)
    if not empregador:
        empregador = db.query(models.IdeEmpregador).first()
        if empregador:
            logging.warning(f"[S2501 XML] FALLBACK: usando primeiro empregador id={empregador.id} nrInsc={empregador.nrinsc}. Verifique vinculação do trabalhador CPF {cpf_trab}.")
    
    if not empregador:
        raise ValueError("Dados do empregador não encontrados")
    
    # Buscar dados do processo via EvtContProc
    evt_cont_proc = db.query(models.EvtContProc).filter(
        models.EvtContProc.nrProcTrab == processo
    ).first()
    
    if not evt_cont_proc:
        # Fallback para IdeProc se não encontrar em EvtContProc
        processo_db = db.query(models.IdeProc).filter(
            models.IdeProc.nrProc == processo
        ).first()
        if not processo_db:
            raise ValueError(f"Processo {processo} não encontrado")
    
    # Verificar se há parcelamento
    has_parcelamento = trabalhador.has_installment
    
    # Determinar qual parcela estamos gerando
    # NOTA: nro_parcela vem da tabela parcelamento (INSS) onde 1 = primeira parcela (base-1)
    # Todas as tabelas de parcelamento usam base-1 (1, 2, 3...)
    parcela_atual = nro_parcela if nro_parcela is not None else 1
    # A primeira parcela é quando parcela_atual == 1 (base-1 da tabela parcelamento)
    is_primeira_parcela = parcela_atual == 1
    # Para exibição e busca, usamos o mesmo valor (já é base-1)
    parcela_irrf = parcela_atual  # Já está em base-1
    
    # Buscar dados de IRRF - depende se há parcelamento ou não
    # Limpar CPF para busca na tabela parcelamento
    cpf_limpo = format_cpf(cpf_trab)
    
    if has_parcelamento:
        # PARCELAMENTO: Buscar período de pagamento da tabela parcelamento (INSS)
        # que contém o campo mesano_pagto correto para cada parcela
        parcela_inss = db.query(models.parcelamento).filter(
            models.parcelamento.cpf == cpf_limpo,
            models.parcelamento.proceso == processo,
            models.parcelamento.parcela == parcela_atual
        ).first()
        
        # Obter período de pagamento da parcela da tabela parcelamento
        if parcela_inss and parcela_inss.mesano_pagto:
            # mesano_pagto é date, converter para string YYYY-MM
            if hasattr(parcela_inss.mesano_pagto, 'strftime'):
                per_apur_pgto_parcela = parcela_inss.mesano_pagto.strftime('%Y-%m')
            else:
                per_apur_pgto_parcela = str(parcela_inss.mesano_pagto)[:7]
        else:
            per_apur_pgto_parcela = evt_cont_proc.perApurPgto if evt_cont_proc else None
        
        # Buscar dados de IRRF parcelados (se existirem)
        cr_irrf_parcelamento = db.query(models.ParcelamentoCRIRRF).filter(
            models.ParcelamentoCRIRRF.ide_trab_id == trabalhador.id,
            models.ParcelamentoCRIRRF.nro_parcela == parcela_atual
        ).all()
        
        # Buscar códigos originais para dados complementares (infoRRA, dedDepen, etc.)
        cr_irrf_list_original = db.query(models.InfoCRIRRF).filter(
            models.InfoCRIRRF.ide_trab_id == trabalhador.id
        ).all()
        
        # Calcular total de parcelas para divisão dos valores de IRRF
        from sqlalchemy import func
        total_parcelas = db.query(func.max(models.parcelamento.parcela)).filter(
            models.parcelamento.cpf == cpf_limpo,
            models.parcelamento.proceso == processo
        ).scalar() or 1
    else:
        # SEM PARCELAMENTO: Usar tabelas info_crirfs e info_irs (comportamento padrão)
        cr_irrf_parcelamento = None
        per_apur_pgto_parcela = None
        cr_irrf_list_original = db.query(models.InfoCRIRRF).filter(
            models.InfoCRIRRF.ide_trab_id == trabalhador.id
        ).all()
    
    # Buscar períodos de cálculo da tabela CalcTrib (usado apenas quando SEM parcelamento)
    # COM parcelamento: usa diretamente a tabela parcelamento, agrupada por período
    if not has_parcelamento:
        periodos = db.query(models.CalcTrib).filter(
            models.CalcTrib.ide_trab_id == trabalhador.id
        ).order_by(models.CalcTrib.perRef).all()
    else:
        periodos = []  # Com parcelamento, usamos a tabela parcelamento diretamente
    
    # Criar estrutura XML
    nsmap = {
        None: "http://www.esocial.gov.br/schema/evt/evtContProc/v_S_01_03_00",
        "xsi": "http://www.w3.org/2001/XMLSchema-instance"
    }
    
    # Elemento raiz
    root = etree.Element("eSocial", nsmap=nsmap)
    
    # Gerar ID único do evento
    # REGRA_VALIDA_ID_EVENTO: ID{tpInsc(1)}{nrInsc(14)}{YYYYMMDDHHMMSS(14)}{seq(5)} = 36 chars
    # nrInsc no ID: CNPJ raiz (8 dig) padded com zeros à direita até 14, ou CPF (11 dig) padded até 14
    import random as _random
    emp_tp_insc = str(empregador.tpInsc) if hasattr(empregador, 'tpInsc') and empregador.tpInsc else "1"
    emp_nr_insc_raw = ''.join(filter(str.isdigit, str(empregador.nrinsc or '')))
    if emp_tp_insc == '1':
        # CNPJ: usar raiz (8 dig) + 6 zeros para ID
        emp_nr_insc_id = emp_nr_insc_raw[:8].ljust(14, '0')
    else:
        # CPF: usar 11 dig + 3 zeros para ID
        emp_nr_insc_id = emp_nr_insc_raw[:11].ljust(14, '0')
    timestamp_id = datetime.now().strftime('%Y%m%d%H%M%S')  # 14 dígitos
    seq = str(_random.randint(10000, 99999))  # 5 dígitos
    evento_id = f"ID{emp_tp_insc}{emp_nr_insc_id}{timestamp_id}{seq}"
    
    # evtContProc (S-2501 - Informações de Contribuições Decorrentes de Processo Trabalhista)
    evt = etree.SubElement(root, "evtContProc", Id=evento_id)
    
    # ideEvento
    ide_evento = etree.SubElement(evt, "ideEvento")
    etree.SubElement(ide_evento, "indRetif").text = ind_retif  # 1 = Original, 2 = Retificação
    # nrRecibo: OBRIGATÓRIO apenas se indRetif=2 (retificação). Se indRetif=1, OMITIR o elemento (XSD pattern não aceita vazio)
    if ind_retif == "2" and nr_recibo:
        etree.SubElement(ide_evento, "nrRecibo").text = nr_recibo
    etree.SubElement(ide_evento, "tpAmb").text = ESOCIAL_TP_AMB  # 1 = Produção, 2 = Homologação (via config.py)
    etree.SubElement(ide_evento, "procEmi").text = "1"  # 1 = Aplicação do empregador
    etree.SubElement(ide_evento, "verProc").text = "1.0"
    
    # ideEmpregador - usar ideTransmissor se fornecido, caso contrário usar empregador
    # REGRA 646: empregador não-público deve usar CNPJ raiz (8 dígitos) em ideEmpregador
    ide_empregador = etree.SubElement(evt, "ideEmpregador")
    if ide_transmissor:
        etree.SubElement(ide_empregador, "tpInsc").text = str(ide_transmissor.get("tpInsc", "1"))
        nr_insc = ide_transmissor.get("nrInsc", "")
        if ide_transmissor.get("tpInsc") == "1":
            etree.SubElement(ide_empregador, "nrInsc").text = format_cnpj_raiz(nr_insc)
        else:
            etree.SubElement(ide_empregador, "nrInsc").text = format_cpf(nr_insc)
    else:
        emp_tp = str(empregador.tpInsc) if hasattr(empregador, 'tpInsc') and empregador.tpInsc else "1"
        etree.SubElement(ide_empregador, "tpInsc").text = emp_tp
        if emp_tp == "2":
            etree.SubElement(ide_empregador, "nrInsc").text = format_cpf(empregador.nrinsc)
        else:
            etree.SubElement(ide_empregador, "nrInsc").text = format_cnpj_raiz(empregador.nrinsc)
    
    # ideProc - estrutura com período de pagamento
    ide_proc = etree.SubElement(evt, "ideProc")
    
    # Usar dados do EvtContProc se disponível
    if evt_cont_proc:
        # XSD TS_nrProcTrab: pattern \d{15}|\d{20} — apenas dígitos, sem hifens/pontos
        nr_proc_limpo = ''.join(filter(str.isdigit, evt_cont_proc.nrProcTrab or ''))
        etree.SubElement(ide_proc, "nrProcTrab").text = nr_proc_limpo
        
        # Período de pagamento: usar da parcela se houver parcelamento
        if has_parcelamento and per_apur_pgto_parcela:
            # Formatar período MM/YYYY para YYYY-MM
            etree.SubElement(ide_proc, "perApurPgto").text = format_periodo(per_apur_pgto_parcela)
        elif evt_cont_proc.perApurPgto:
            etree.SubElement(ide_proc, "perApurPgto").text = format_periodo(evt_cont_proc.perApurPgto)
        
        # Campo obs: concatenar lançamento do usuário com informação da parcela
        if evt_cont_proc.obs:
            obs_base = str(evt_cont_proc.obs)
            
            # Se há parcelamento, adicionar informação da parcela
            if has_parcelamento:
                # Determinar ordinal da parcela (1ª, 2ª, 3ª, etc.) - usar parcela_irrf (base-1)
                ordinal_map = {1: "1ª", 2: "2ª", 3: "3ª", 4: "4ª", 5: "5ª", 6: "6ª", 7: "7ª", 8: "8ª", 9: "9ª", 10: "10ª", 11: "11ª", 12: "12ª"}
                ordinal = ordinal_map.get(parcela_irrf, f"{parcela_irrf}ª")
                
                # Verificar tipo de parcelamento (judicial ou acordo trabalhista)
                installment_type = trabalhador.installment_type or "acordo"
                
                if installment_type.lower() in ["judicial", "judicialmente"]:
                    obs_texto = f"{obs_base} {ordinal} parcela Judicial"
                else:
                    # Acordo Trabalhista - art. 916 CPC
                    obs_texto = f"{obs_base} {ordinal} parcela art. 916 CPC"
            else:
                obs_texto = obs_base
            
            etree.SubElement(ide_proc, "obs").text = obs_texto[:999]
    else:
        # Fallback para IdeProc
        nr_proc_fallback = ''.join(filter(str.isdigit, processo_db.nrProc or ''))
        etree.SubElement(ide_proc, "nrProcTrab").text = nr_proc_fallback
    
    # ideTrab - CPF como atributo
    ide_trab = etree.SubElement(evt, "ideTrab", cpfTrab=format_cpf(cpf_trab))
    
    # calcTrib - Nova estrutura agrupada por período
    # COM PARCELAMENTO: Buscar da tabela parcelamento filtrado por nro_parcela, agrupar por periodo
    # SEM PARCELAMENTO: Usar tabela CalcTrib e ResultCalc
    
    # NOTA: Na tabela parcelamento (INSS), o campo 'parcela' começa em 1
    # parcela 1 = 1ª parcela, parcela 2 = 2ª parcela, etc.
    # parcela_atual já está em base-1, então usamos diretamente
    parcela_indice_tabela = parcela_atual  # Já está em base-1
    
    if has_parcelamento:
        # === COM PARCELAMENTO ===
        # Buscar todos os registros desta parcela, agrupados por período
        from sqlalchemy import distinct
        
        # Buscar períodos distintos para esta parcela (usando índice base-1)
        parcelas_desta_parcela = db.query(models.parcelamento).filter(
            models.parcelamento.cpf == cpf_limpo,
            models.parcelamento.proceso == processo,
            models.parcelamento.parcela == parcela_indice_tabela
        ).order_by(models.parcelamento.periodo).all()
        
        # Agrupar por período (pode haver múltiplos registros por período)
        periodos_dict = {}
        for parcela_reg in parcelas_desta_parcela:
            periodo_key = parcela_reg.periodo  # Ex: date(2025, 5, 1)
            if periodo_key not in periodos_dict:
                periodos_dict[periodo_key] = []
            periodos_dict[periodo_key].append(parcela_reg)
        
        # Gerar calcTrib para cada período
        for periodo_date, parcela_registros in periodos_dict.items():
            # Formatar período para YYYY-MM
            if hasattr(periodo_date, 'strftime'):
                perRef_formatado = periodo_date.strftime("%Y-%m")
            else:
                perRef_formatado = str(periodo_date)[:7]
            
            # Usar primeiro registro para basecal e basecaldec (normalmente só há um por período/parcela)
            primeiro_reg = parcela_registros[0]
            vrBcCpMensal_valor = primeiro_reg.basecal or 0
            vrBcCp13_valor = primeiro_reg.basecaldec or 0
            
            # Criar elemento calcTrib com atributos
            calc_trib_elem = etree.SubElement(
                ide_trab, 
                "calcTrib",
                perRef=perRef_formatado,
                vrBcCp13=format_decimal(vrBcCp13_valor),
                vrBcCpMensal=format_decimal(vrBcCpMensal_valor)
            )
            
            # Adicionar infoCRContrib com valores das contribuições desta parcela/período
            for parcela_reg in parcela_registros:
                # Lista de contribuições: (valor, codigo_receita)
                contribuicoes = [
                    (parcela_reg.insstotal, parcela_reg.codreceitainss),
                    (parcela_reg.gilrat, parcela_reg.codreceitagilrat),
                    (parcela_reg.contribpatronal, parcela_reg.contribpatrondecreceita),
                    (parcela_reg.saleduc, parcela_reg.saleducreceita),
                    (parcela_reg.incra, parcela_reg.incrareceita),
                    (parcela_reg.senai, parcela_reg.senaireceita),
                    (parcela_reg.sesi, parcela_reg.sesireceita),
                    (parcela_reg.sebrae, parcela_reg.sebraireceita),
                    (parcela_reg.senac, parcela_reg.senacreceita),
                    (parcela_reg.sesc, parcela_reg.sescreceita),
                    (parcela_reg.dpc, parcela_reg.dpcreceita),
                    (parcela_reg.fundaerov, parcela_reg.fundaerocreceita),
                    (parcela_reg.sest, parcela_reg.sestreceita),
                    (parcela_reg.senat, parcela_reg.senatreceita),
                    (parcela_reg.senar, parcela_reg.senarreceita),
                    (parcela_reg.sescoop, parcela_reg.sescoopreceita),
                ]
                
                # Adicionar apenas contribuições com valor > 0
                for valor, codigo in contribuicoes:
                    if valor and float(valor) > 0 and codigo:
                        etree.SubElement(
                            calc_trib_elem,
                            "infoCRContrib",
                            tpCR=str(codigo),
                            vrCR=format_decimal(valor)
                        )
    
    elif periodos:
        # === SEM PARCELAMENTO ===
        # Determinar fonte de dados: cálculo automático (ResultCalc) tem prioridade sobre
        # lançamento manual (InfoCRContrib). São mutuamente exclusivos por CPF no frontend.
        usa_result_calc = db.query(models.ResultCalc).filter(
            models.ResultCalc.cpf == cpf_trab,
            models.ResultCalc.proceso == processo
        ).first() is not None
        
        logging.info(f"[S2501 XML] Fonte infoCRContrib: {'ResultCalc (cálculo automático)' if usa_result_calc else 'InfoCRContrib (lançamento manual)'}")
        
        for periodo in periodos:
            # Criar elemento calcTrib com atributos
            calc_trib_elem = etree.SubElement(
                ide_trab, 
                "calcTrib",
                perRef=format_periodo(periodo.perRef),
                vrBcCp13=format_decimal(periodo.vrBcCp13 or 0),
                vrBcCpMensal=format_decimal(periodo.vrBcCpMensal or 0)
            )
            
            if usa_result_calc:
                # CÁLCULO AUTOMÁTICO: usar tabela ResultCalc (filtrada por CPF + processo)
                periodo_str = periodo.perRef  # Ex: "05/2025"
                if periodo_str and '/' in periodo_str:
                    mes, ano = periodo_str.split('/')
                    periodo_date = f"{ano}-{mes.zfill(2)}-01"
                    
                    result_calc = db.query(models.ResultCalc).filter(
                        models.ResultCalc.cpf == cpf_trab,
                        models.ResultCalc.proceso == processo,
                        models.ResultCalc.periodo == periodo_date
                    ).first()
                    
                    if result_calc:
                        contribuicoes = [
                            (result_calc.insstotal, result_calc.codreceitainss),
                            (result_calc.gilrat, result_calc.codreceitagilrat),
                            (result_calc.contribpatronal, result_calc.contribpatrondecreceita),
                            (result_calc.saleduc, result_calc.saleducreceita),
                            (result_calc.incra, result_calc.incrareceita),
                            (result_calc.senai, result_calc.senaireceita),
                            (result_calc.sesi, result_calc.sesireceita),
                            (result_calc.sebrae, result_calc.sebraireceita),
                            (result_calc.senac, result_calc.senacreceita),
                            (result_calc.sesc, result_calc.sescreceita),
                            (result_calc.dpc, result_calc.dpcreceita),
                            (result_calc.fundaerov, result_calc.fundaerocreceita),
                            (result_calc.sest, result_calc.sestreceita),
                            (result_calc.senat, result_calc.senatreceita),
                            (result_calc.senar, result_calc.senarreceita),
                            (result_calc.sescoop, result_calc.sescoopreceita),
                        ]
                        
                        for valor, codigo in contribuicoes:
                            if valor and float(valor) > 0 and codigo:
                                etree.SubElement(
                                    calc_trib_elem,
                                    "infoCRContrib",
                                    tpCR=str(codigo),
                                    vrCR=format_decimal(valor)
                                )
            else:
                # LANÇAMENTO MANUAL: usar tabela InfoCRContrib (via CalcTrib do trabalhador)
                cr_contrib = db.query(models.InfoCRContrib).filter(
                    models.InfoCRContrib.calc_trib_id == periodo.id
                ).all()
                
                for cr in cr_contrib:
                    etree.SubElement(
                        calc_trib_elem,
                        "infoCRContrib",
                        tpCR=format_tpcr_s2501(cr.tpCR),
                        vrCR=format_decimal(cr.vrCR)
                    )
    
    # infoCRIRRF - Estrutura com suporte a parcelamento
    # Se houver parcelamento, usar dados das tabelas de parcelamento
    # Se não houver parcelamento, usar tabelas originais
    
    if has_parcelamento and cr_irrf_parcelamento:
        # === PARCELAMENTO: Usar tabelas info_crirfs_p e info_irs_p ===
        for parcela_cr in cr_irrf_parcelamento:
            # Buscar InfoIR parcelado correspondente
            # NOTA: ParcelamentoIR usa nro_parcela base-1 (1, 2, 3...)
            parcela_ir = db.query(models.ParcelamentoIR).filter(
                models.ParcelamentoIR.ide_trab_id == trabalhador.id,
                models.ParcelamentoIR.info_crirrf_id == parcela_cr.info_crirrf_id,
                models.ParcelamentoIR.nro_parcela == parcela_irrf
            ).first()
            
            info_cr_irrf_elem = etree.SubElement(
                ide_trab,
                "infoCRIRRF",
                tpCR=format_tpcr_s2501(parcela_cr.tpCR),
                vrCR=format_decimal(parcela_cr.vrCR)
            )
            
            # Adicionar vrCR13 se existir
            if parcela_cr.vrCR13 and float(parcela_cr.vrCR13) > 0:
                info_cr_irrf_elem.set("vrCR13", format_decimal(parcela_cr.vrCR13))
            
            # infoIR - usar dados da tabela de parcelamento
            if parcela_ir:
                info_ir_elem = etree.SubElement(info_cr_irrf_elem, "infoIR")
                
                if parcela_ir.vrRendTrib is not None and float(parcela_ir.vrRendTrib) > 0:
                    info_ir_elem.set("vrRendTrib", format_decimal(parcela_ir.vrRendTrib))
                if parcela_ir.vrRendTrib13 is not None and float(parcela_ir.vrRendTrib13) > 0:
                    info_ir_elem.set("vrRendTrib13", format_decimal(parcela_ir.vrRendTrib13))
                if parcela_ir.vrRendMoleGrave is not None and float(parcela_ir.vrRendMoleGrave) > 0:
                    info_ir_elem.set("vrRendMoleGrave", format_decimal(parcela_ir.vrRendMoleGrave))
                if parcela_ir.vrRendMoleGrave13 is not None and float(parcela_ir.vrRendMoleGrave13) > 0:
                    info_ir_elem.set("vrRendMoleGrave13", format_decimal(parcela_ir.vrRendMoleGrave13))
                if parcela_ir.vrRendIsen65 is not None and float(parcela_ir.vrRendIsen65) > 0:
                    info_ir_elem.set("vrRendIsen65", format_decimal(parcela_ir.vrRendIsen65))
                if parcela_ir.vrRendIsen65Dec is not None and float(parcela_ir.vrRendIsen65Dec) > 0:
                    info_ir_elem.set("vrRendIsen65Dec", format_decimal(parcela_ir.vrRendIsen65Dec))
                if parcela_ir.vrJurosMora is not None and float(parcela_ir.vrJurosMora) > 0:
                    info_ir_elem.set("vrJurosMora", format_decimal(parcela_ir.vrJurosMora))
                if parcela_ir.vrJurosMora13 is not None and float(parcela_ir.vrJurosMora13) > 0:
                    info_ir_elem.set("vrJurosMora13", format_decimal(parcela_ir.vrJurosMora13))
                if parcela_ir.vrPrevOficial is not None and float(parcela_ir.vrPrevOficial) > 0:
                    info_ir_elem.set("vrPrevOficial", format_decimal(parcela_ir.vrPrevOficial))
                if parcela_ir.vrPrevOficial13 is not None and float(parcela_ir.vrPrevOficial13) > 0:
                    info_ir_elem.set("vrPrevOficial13", format_decimal(parcela_ir.vrPrevOficial13))
                if parcela_ir.vlrRendIsenNTrib is not None and float(parcela_ir.vlrRendIsenNTrib) > 0:
                    info_ir_elem.set("vrRendIsenNTrib", format_decimal(parcela_ir.vlrRendIsenNTrib))
                if parcela_ir.descRedimentolsenNTrib:
                    info_ir_elem.set("descIsenNTrib", str(parcela_ir.descRedimentolsenNTrib))
            
            # Na 1ª parcela, incluir também infoRRA, dedDepen, penAlim, etc. dos dados originais
            if is_primeira_parcela:
                # Buscar dados originais do InfoCRIRRF para obter infoRRA, dedDepen, etc.
                cr_irrf_original = db.query(models.InfoCRIRRF).filter(
                    models.InfoCRIRRF.id == parcela_cr.info_crirrf_id
                ).first()
                
                if cr_irrf_original:
                    _add_info_rra(info_cr_irrf_elem, cr_irrf_original)
                    _add_ded_depen(info_cr_irrf_elem, cr_irrf_original)
                    _add_pen_alim(info_cr_irrf_elem, cr_irrf_original)
                    _add_info_proc_ret(info_cr_irrf_elem, cr_irrf_original)
    
    elif cr_irrf_list_original:
        # === SEM PARCELAMENTO ou COM PARCELAMENTO SEM DADOS DE IRRF PARCELADOS ===
        # Usar tabelas info_crirfs e info_irs (comportamento original)
        # MAS: Se há parcelamento, dividir valores pelo total de parcelas
        # E só adiciona infoRRA, dedDepen, penAlim, infoProcRet na 1ª parcela
        
        # Fator de divisão: se há parcelamento, dividir pelo total; caso contrário, usar valor total
        fator_divisao = total_parcelas if has_parcelamento else 1
        
        for cr_irrf in cr_irrf_list_original:
            # Dividir vrCR pelo número de parcelas
            vrCR_dividido = float(cr_irrf.vrCR) / fator_divisao if cr_irrf.vrCR else 0
            
            info_cr_irrf_elem = etree.SubElement(
                ide_trab,
                "infoCRIRRF",
                tpCR=format_tpcr_s2501(cr_irrf.tpCR),
                vrCR=format_decimal(vrCR_dividido)
            )
            
            # infoIR - dividir valores pelo número de parcelas, omitir campos zerados
            if cr_irrf.infoIR:
                info_ir = cr_irrf.infoIR
                info_ir_elem = etree.SubElement(info_cr_irrf_elem, "infoIR")
                
                # Função auxiliar para dividir valor
                def dividir_valor(valor):
                    if valor is None:
                        return None
                    return float(valor) / fator_divisao
                
                # Adicionar campos do infoIR apenas se valor > 0 (evita rejeição eSocial)
                if info_ir.vrJurosMora is not None and float(info_ir.vrJurosMora) > 0:
                    info_ir_elem.set("vrJurosMora", format_decimal(dividir_valor(info_ir.vrJurosMora)))
                if info_ir.vrJurosMora13 is not None and float(info_ir.vrJurosMora13) > 0:
                    info_ir_elem.set("vrJurosMora13", format_decimal(dividir_valor(info_ir.vrJurosMora13)))
                if info_ir.vrPrevOficial is not None and float(info_ir.vrPrevOficial) > 0:
                    info_ir_elem.set("vrPrevOficial", format_decimal(dividir_valor(info_ir.vrPrevOficial)))
                if info_ir.vrPrevOficial13 is not None and float(info_ir.vrPrevOficial13) > 0:
                    info_ir_elem.set("vrPrevOficial13", format_decimal(dividir_valor(info_ir.vrPrevOficial13)))
                if info_ir.vrRendTrib is not None and float(info_ir.vrRendTrib) > 0:
                    info_ir_elem.set("vrRendTrib", format_decimal(dividir_valor(info_ir.vrRendTrib)))
                if info_ir.vrRendTrib13 is not None and float(info_ir.vrRendTrib13) > 0:
                    info_ir_elem.set("vrRendTrib13", format_decimal(dividir_valor(info_ir.vrRendTrib13)))
                if info_ir.vrRendMoleGrave is not None and float(info_ir.vrRendMoleGrave) > 0:
                    info_ir_elem.set("vrRendMoleGrave", format_decimal(dividir_valor(info_ir.vrRendMoleGrave)))
                if info_ir.vrRendMoleGrave13 is not None and float(info_ir.vrRendMoleGrave13) > 0:
                    info_ir_elem.set("vrRendMoleGrave13", format_decimal(dividir_valor(info_ir.vrRendMoleGrave13)))
                if info_ir.vrRendIsen65 is not None and float(info_ir.vrRendIsen65) > 0:
                    info_ir_elem.set("vrRendIsen65", format_decimal(dividir_valor(info_ir.vrRendIsen65)))
                if info_ir.vrRendIsen65Dec is not None and float(info_ir.vrRendIsen65Dec) > 0:
                    info_ir_elem.set("vrRendIsen65Dec", format_decimal(dividir_valor(info_ir.vrRendIsen65Dec)))
                
                # Outros Rendimentos Isentos e Descrição (também divididos)
                if info_ir.vlrRendIsenNTrib is not None and float(info_ir.vlrRendIsenNTrib) > 0:
                    info_ir_elem.set("vrRendIsenNTrib", format_decimal(dividir_valor(info_ir.vlrRendIsenNTrib)))
                if info_ir.descRedimentolsenNTrib:
                    info_ir_elem.set("descIsenNTrib", str(info_ir.descRedimentolsenNTrib))
                
                # rendIsen0561 (se houver valores) - também divididos pelo fator
                if info_ir.rendIsen0561:
                    rend_isen = info_ir.rendIsen0561
                    # Verificar se há pelo menos um valor > 0
                    tem_valores = any([
                        rend_isen.vlrDiarias and float(rend_isen.vlrDiarias) > 0,
                        rend_isen.vlrAjudaCusto and float(rend_isen.vlrAjudaCusto) > 0,
                        rend_isen.vlrindResContrato and float(rend_isen.vlrindResContrato) > 0,
                        rend_isen.vlrAbonoPec and float(rend_isen.vlrAbonoPec) > 0,
                        rend_isen.vlrAuxMoradia and float(rend_isen.vlrAuxMoradia) > 0
                    ])
                    
                    if tem_valores:
                        rend_isen_elem = etree.SubElement(info_ir_elem, "rendIsen0561")
                        if rend_isen.vlrDiarias and float(rend_isen.vlrDiarias) > 0:
                            rend_isen_elem.set("vlrDiarias", format_decimal(dividir_valor(rend_isen.vlrDiarias)))
                        if rend_isen.vlrAjudaCusto and float(rend_isen.vlrAjudaCusto) > 0:
                            rend_isen_elem.set("vlrAjudaCusto", format_decimal(dividir_valor(rend_isen.vlrAjudaCusto)))
                        if rend_isen.vlrindResContrato and float(rend_isen.vlrindResContrato) > 0:
                            rend_isen_elem.set("vlrindResContrato", format_decimal(dividir_valor(rend_isen.vlrindResContrato)))
                        if rend_isen.vlrAbonoPec and float(rend_isen.vlrAbonoPec) > 0:
                            rend_isen_elem.set("vlrAbonoPec", format_decimal(dividir_valor(rend_isen.vlrAbonoPec)))
                        if rend_isen.vlrAuxMoradia and float(rend_isen.vlrAuxMoradia) > 0:
                            rend_isen_elem.set("vlrAuxMoradia", format_decimal(dividir_valor(rend_isen.vlrAuxMoradia)))
            
            # infoRRA, dedDepen, penAlim, infoProcRet - só na 1ª parcela quando há parcelamento
            # Esses campos NÃO são parcelados e devem aparecer apenas uma vez
            if not has_parcelamento or is_primeira_parcela:
                # infoRRA
                if cr_irrf.infoRRA:
                    info_rra = cr_irrf.infoRRA
                    info_rra_elem = etree.SubElement(info_cr_irrf_elem, "infoRRA")
                    
                    if info_rra.descRRA:
                        info_rra_elem.set("descRRA", str(info_rra.descRRA))
                    if info_rra.qtdMesesRRA is not None:
                        info_rra_elem.set("qtdMesesRRA", str(info_rra.qtdMesesRRA))
                    
                    # despProcJud
                    if info_rra.despProcJud:
                        desp_proc = info_rra.despProcJud
                        desp_proc_elem = etree.SubElement(info_rra_elem, "despProcJud")
                        
                        if desp_proc.vlrDespAdvogados is not None:
                            desp_proc_elem.set("vlrDespAdvogados", format_decimal(desp_proc.vlrDespAdvogados))
                        if desp_proc.vlrDespCustas is not None:
                            desp_proc_elem.set("vlrDespCustas", format_decimal(desp_proc.vlrDespCustas))
                    
                    # ideAdv - incluir apenas se vlrDespAdvogados > 0
                    if info_rra.ideAdv and info_rra.despProcJud and info_rra.despProcJud.vlrDespAdvogados:
                        if float(info_rra.despProcJud.vlrDespAdvogados) > 0:
                            for adv in info_rra.ideAdv:
                                ide_adv_elem = etree.SubElement(info_rra_elem, "ideAdv")
                                
                                if adv.tplnsc is not None:
                                    ide_adv_elem.set("tpInsc", str(adv.tplnsc))
                                if adv.nrlnsc:
                                    # Remover formatação do CPF/CNPJ
                                    ide_adv_elem.set("nrInsc", format_cpf(adv.nrlnsc))
                                if adv.vlrAdv is not None:
                                    ide_adv_elem.set("vlrAdv", format_decimal(adv.vlrAdv))
                
                # rendIsen0561
                if cr_irrf.infoIR and cr_irrf.infoIR.rendIsen0561:
                    rend_isen = cr_irrf.infoIR.rendIsen0561
                    rend_isen_elem = etree.SubElement(info_cr_irrf_elem, "rendIsen0561")
                    
                    if rend_isen.vlrDiarias is not None:
                        rend_isen_elem.set("vlrDiarias", format_decimal(rend_isen.vlrDiarias))
                    if rend_isen.vlrAjudaCusto is not None:
                        rend_isen_elem.set("vlrAjudaCusto", format_decimal(rend_isen.vlrAjudaCusto))
                    if rend_isen.vlrindResContrato is not None:
                        rend_isen_elem.set("vlrindResContrato", format_decimal(rend_isen.vlrindResContrato))
                    if rend_isen.vlrAbonoPec is not None:
                        rend_isen_elem.set("vlrAbonoPec", format_decimal(rend_isen.vlrAbonoPec))
                    if rend_isen.vlrAuxMoradia is not None:
                        rend_isen_elem.set("vlrAuxMoradia", format_decimal(rend_isen.vlrAuxMoradia))
                
                # dedDepen
                if cr_irrf.dedDepen:
                    ded_depen = cr_irrf.dedDepen
                    ded_depen_elem = etree.SubElement(info_cr_irrf_elem, "dedDepen")
                    
                    if ded_depen.tpRend is not None:
                        ded_depen_elem.set("tpRend", str(ded_depen.tpRend))
                    if ded_depen.cpfDep:
                        ded_depen_elem.set("cpfDep", format_cpf(ded_depen.cpfDep))
                    if ded_depen.vlrDeducao is not None:
                        ded_depen_elem.set("vlrDeducao", format_decimal(ded_depen.vlrDeducao))
                
                # penAlim
                if cr_irrf.penAlim:
                    pen_alim = cr_irrf.penAlim
                    pen_alim_elem = etree.SubElement(info_cr_irrf_elem, "penAlim")
                    
                    if pen_alim.tpRend is not None:
                        pen_alim_elem.set("tpRend", str(pen_alim.tpRend))
                    if pen_alim.cpfDep:
                        pen_alim_elem.set("cpfDep", format_cpf(pen_alim.cpfDep))
                    if pen_alim.vlrPensao is not None:
                        pen_alim_elem.set("vlrPensao", format_decimal(pen_alim.vlrPensao))
                
                # infoProcRet e infoValores
                if cr_irrf.infoProcRet:
                    info_proc_ret = cr_irrf.infoProcRet
                    info_proc_ret_elem = etree.SubElement(info_cr_irrf_elem, "infoProcRet")
                    
                    if info_proc_ret.tpProcRet is not None:
                        info_proc_ret_elem.set("tpProcRet", str(info_proc_ret.tpProcRet))
                    if info_proc_ret.nrProcRet:
                        info_proc_ret_elem.set("nrProcRet", str(info_proc_ret.nrProcRet))
                    if info_proc_ret.codSusp:
                        info_proc_ret_elem.set("codSusp", str(info_proc_ret.codSusp))
                    
                    # infoValores
                    if info_proc_ret.infoValores:
                        info_valores = info_proc_ret.infoValores
                        info_valores_elem = etree.SubElement(info_proc_ret_elem, "infoValores")
                        
                        if info_valores.indApuracao is not None:
                            info_valores_elem.set("indApuracao", str(info_valores.indApuracao))
                        if info_valores.vlrNRetido is not None:
                            info_valores_elem.set("vlrNRetido", format_decimal(info_valores.vlrNRetido))
                        if info_valores.vlrDepJud is not None:
                            info_valores_elem.set("vlrDepJud", format_decimal(info_valores.vlrDepJud))
                        if info_valores.vlrCmpAnoCal is not None:
                            info_valores_elem.set("vlrCmpAnoCal", format_decimal(info_valores.vlrCmpAnoCal))
                        if info_valores.vlrCmpAnoAnt is not None:
                            info_valores_elem.set("vlrCmpAnoAnt", format_decimal(info_valores.vlrCmpAnoAnt))
                        if info_valores.vlrRendSusp is not None:
                            info_valores_elem.set("vlrRendSusp", format_decimal(info_valores.vlrRendSusp))
                        
                        # dedSusp
                        if info_valores.dedSusp:
                            for ded_susp in info_valores.dedSusp:
                                ded_susp_elem = etree.SubElement(info_valores_elem, "dedSusp")
                                
                                if ded_susp.indTpDeducao is not None:
                                    ded_susp_elem.set("indTpDeducao", str(ded_susp.indTpDeducao))
                                if ded_susp.vlrDedSusp is not None:
                                    ded_susp_elem.set("vlrDedSusp", format_decimal(ded_susp.vlrDedSusp))
                                
                                # benefPen
                                if ded_susp.benefPen:
                                    for benef_pen in ded_susp.benefPen:
                                        benef_pen_elem = etree.SubElement(ded_susp_elem, "benefPen")
                                        
                                        if benef_pen.cpfDep:
                                            benef_pen_elem.set("cpfDep", format_cpf(benef_pen.cpfDep))
                                        if benef_pen.vlrDepenSusp is not None:
                                            benef_pen_elem.set("vlrDepenSusp", format_decimal(benef_pen.vlrDepenSusp))
    
    # infoIRComplem - SOMENTE NA 1ª PARCELA (quando há parcelamento)
    if (not has_parcelamento or is_primeira_parcela) and trabalhador.infoIRComplem:
        info_ir_complem = trabalhador.infoIRComplem
        info_ir_complem_elem = etree.SubElement(ide_trab, "infoIRComplem")
        
        if info_ir_complem.dtLaudo:
            info_ir_complem_elem.set("dtLaudo", info_ir_complem.dtLaudo.strftime("%Y-%m-%d"))
        
        # infoDep
        if info_ir_complem.infoDep:
            for info_dep in info_ir_complem.infoDep:
                info_dep_elem = etree.SubElement(info_ir_complem_elem, "infoDep")
                
                if info_dep.cpfDep:
                    info_dep_elem.set("cpfDep", format_cpf(info_dep.cpfDep))
                if info_dep.dtNascto:
                    info_dep_elem.set("dtNascto", info_dep.dtNascto.strftime("%Y-%m-%d"))
                if info_dep.nome:
                    info_dep_elem.set("nome", str(info_dep.nome))
                if info_dep.depIRRF:
                    info_dep_elem.set("depIRRF", str(info_dep.depIRRF))
                if info_dep.tpDep:
                    info_dep_elem.set("tpDep", str(info_dep.tpDep))
                if info_dep.descrDep:
                    info_dep_elem.set("descrDep", str(info_dep.descrDep))
    
    # Converter para string XML formatada
    xml_string = etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    ).decode('utf-8')
    
    # Contar registros IRRF usados
    total_cr_irrf = len(cr_irrf_parcelamento) if has_parcelamento and cr_irrf_parcelamento else len(cr_irrf_list_original) if cr_irrf_list_original else 0
    
    # Dados usados para referência
    dados_dict = {
        "evento_id": evento_id,
        "cpf_trabalhador": format_cpf(cpf_trab),
        "cnpj_empregador": format_cnpj_raiz(empregador.nrinsc),
        "nrinsc_empregador_full": empregador.nrinsc,  # CNPJ completo para cnpjEmpr no ReposWebService
        "processo": processo,
        "total_periodos": len(periodos),
        "total_cr_irrf": total_cr_irrf,
        "has_parcelamento": has_parcelamento,
        "nro_parcela": parcela_irrf if has_parcelamento else None,  # Retorna base-1 para exibição
        "per_apur_pgto": per_apur_pgto_parcela if has_parcelamento else (evt_cont_proc.perApurPgto if evt_cont_proc else None)
    }
    
    return xml_string, dados_dict


def generate_s2501_xml_parcelado(
    cpf_trab: str, 
    processo: str, 
    db: Session, 
    ind_retif: str = "1", 
    nr_recibo: str = "",
    ide_transmissor: dict = None
) -> list[tuple[str, dict]]:
    """
    Gera todos os XMLs S-2501 para um trabalhador com parcelamento.
    
    Se não houver parcelamento, retorna apenas um XML.
    Se houver parcelamento, retorna um XML para cada parcela.
    
    Regras de parcelamento:
    - Cada parcela gera um XML separado por período de pagamento
    - 1ª parcela: inclui todos os grupos (ideEmpregador, ideProc, ideTrab, calcTrib, infoCRIRRF, infoIRComplem)
    - 2ª parcela em diante: inclui apenas ideEmpregador, ideProc (com novo período), ideTrab e infoCRIRRF parcelado
    
    Args:
        cpf_trab: CPF do trabalhador
        processo: Número do processo
        db: Sessão do banco de dados
        ind_retif: Indicador de retificação
        nr_recibo: Número do recibo anterior
        ide_transmissor: Dicionário com tpInsc e nrInsc do transmissor (opcional)
        
    Returns:
        Lista de tuplas (xml_string, dados_dict) - um para cada parcela
    """
    # Buscar dados do trabalhador para verificar parcelamento
    trabalhador = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not trabalhador:
        raise ValueError(f"Trabalhador com CPF {cpf_trab} não encontrado")
    
    xmls_gerados = []
    
    # Limpar CPF para busca
    cpf_limpo = format_cpf(cpf_trab)
    
    if trabalhador.has_installment:
        # Descobrir quantas parcelas existem na tabela parcelamento (INSS)
        # Buscar pela tabela parcelamento que contém os dados de parcelamento de INSS
        parcelas_distintas = db.query(models.parcelamento.parcela).filter(
            models.parcelamento.cpf == cpf_limpo,
            models.parcelamento.proceso == processo
        ).distinct().order_by(models.parcelamento.parcela).all()
        
        if parcelas_distintas:
            for (nro_parcela,) in parcelas_distintas:
                xml_string, dados_dict = generate_s2501_xml(
                    cpf_trab=cpf_trab,
                    processo=processo,
                    db=db,
                    ind_retif=ind_retif,
                    nr_recibo=nr_recibo,
                    nro_parcela=nro_parcela,
                    ide_transmissor=ide_transmissor
                )
                xmls_gerados.append((xml_string, dados_dict))
        else:
            # Parcelamento marcado mas sem dados - gerar XML normal
            xml_string, dados_dict = generate_s2501_xml(
                cpf_trab=cpf_trab,
                processo=processo,
                db=db,
                ind_retif=ind_retif,
                nr_recibo=nr_recibo,
                nro_parcela=None,
                ide_transmissor=ide_transmissor
            )
            xmls_gerados.append((xml_string, dados_dict))
    else:
        # Sem parcelamento - gerar XML único
        xml_string, dados_dict = generate_s2501_xml(
            cpf_trab=cpf_trab,
            processo=processo,
            db=db,
            ind_retif=ind_retif,
            nr_recibo=nr_recibo,
            nro_parcela=None,
            ide_transmissor=ide_transmissor
        )
        xmls_gerados.append((xml_string, dados_dict))
    
    return xmls_gerados


def generate_s3500_xml(
    tp_evento: str,
    nr_rec_evt: str,
    nr_proc_trab: str,
    cpf_trab: str = None,
    per_apur_pgto: str = None,
    ide_seq_proc: str = None,
    db: Session = None
) -> tuple[str, dict]:
    """
    Gera XML S-3500 - Exclusão de Eventos - Processo Trabalhista
    
    Args:
        tp_evento: Tipo de evento a ser excluído (S-2500, S-2501 ou S-2555)
        nr_rec_evt: Número do recibo do evento que será excluído
        nr_proc_trab: Número do processo trabalhista
        cpf_trab: CPF do trabalhador (obrigatório se tpEvento = S-2500)
        per_apur_pgto: Período de apuração YYYY-MM (obrigatório se tpEvento = S-2501 ou S-2555)
        ide_seq_proc: Identificador sequencial do processo (exclusivo para S-2501)
        db: Sessão do banco de dados (opcional, usado para buscar dados do empregador)
        
    Returns:
        tuple: (xml_string, dados_dict) - XML gerado e dicionário com dados usados
    """
    # Importar aqui para evitar dependência circular
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import ESOCIAL_TP_AMB
    
    # Validações
    if tp_evento not in ["S-2500", "S-2501", "S-2555"]:
        raise ValueError(f"Tipo de evento inválido: {tp_evento}. Deve ser S-2500, S-2501 ou S-2555")
    
    if tp_evento == "S-2500" and not cpf_trab:
        raise ValueError("CPF do trabalhador é obrigatório quando tpEvento = S-2500")
    
    if tp_evento in ["S-2501", "S-2555"] and not per_apur_pgto:
        raise ValueError(f"Período de apuração é obrigatório quando tpEvento = {tp_evento}")
    
    if tp_evento == "S-2501" and ide_seq_proc:
        # ideSeqProc é opcional, mas se informado, validar formato
        try:
            seq_num = int(ide_seq_proc)
            if seq_num < 1 or seq_num > 999:
                raise ValueError("ideSeqProc deve estar entre 1 e 999")
        except ValueError:
            raise ValueError("ideSeqProc deve ser um número entre 1 e 999")
    
    # Buscar dados do empregador vinculado ao trabalhador/processo (igual S-2501)
    if db:
        empregador = None
        
        # 1) Via trabalhador.company_id
        if cpf_trab:
            trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_trab).first()
            if trab and trab.company_id:
                empregador = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.id == trab.company_id
                ).first()
        
        # 2) Via EvtContProc
        if not empregador and nr_proc_trab:
            evt_proc = db.query(models.EvtContProc).filter(
                models.EvtContProc.nrProcTrab == nr_proc_trab
            ).first()
            if evt_proc and evt_proc.ide_empregador_id:
                empregador = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.id == evt_proc.ide_empregador_id
                ).first()
        
        # 3) Fallback: primeiro
        if not empregador:
            empregador = db.query(models.IdeEmpregador).first()
        
        if not empregador:
            raise ValueError("Dados do empregador não encontrados no banco de dados")
        tp_insc = str(empregador.tpInsc) if hasattr(empregador, 'tpInsc') and empregador.tpInsc else "1"
        nr_insc_raw = ''.join(filter(str.isdigit, str(empregador.nrinsc or '')))
        nr_insc = format_cnpj_raiz(empregador.nrinsc)  # 8 dígitos (raiz) para ideEmpregador
    else:
        # Valores padrão se não tiver banco
        tp_insc = "1"
        nr_insc_raw = "00000000"
        nr_insc = "00000000"  # Deve ser preenchido com dados reais
    
    # Criar estrutura XML
    nsmap = {
        None: "http://www.esocial.gov.br/schema/evt/evtExcProcTrab/v_S_01_03_00",
        "xsi": "http://www.w3.org/2001/XMLSchema-instance"
    }
    
    # Elemento raiz
    root = etree.Element("eSocial", nsmap=nsmap)
    
    # Gerar ID único do evento
    # REGRA_VALIDA_ID_EVENTO: ID{tpInsc(1)}{nrInsc(14)}{YYYYMMDDHHMMSS(14)}{seq(5)} = 36 chars
    import random as _random_s3500
    if tp_insc == '1':
        nr_insc_id = nr_insc_raw[:8].ljust(14, '0')
    else:
        nr_insc_id = nr_insc_raw[:11].ljust(14, '0')
    seq_s3500 = str(_random_s3500.randint(10000, 99999))
    evento_id = f"ID{tp_insc}{nr_insc_id}{datetime.now().strftime('%Y%m%d%H%M%S')}{seq_s3500}"
    
    # evtExcProcTrab
    evt = etree.SubElement(root, "evtExcProcTrab", Id=evento_id)
    
    # ideEvento
    ide_evento = etree.SubElement(evt, "ideEvento")
    etree.SubElement(ide_evento, "tpAmb").text = ESOCIAL_TP_AMB  # 1 = Produção, 2 = Homologação (via config.py)
    etree.SubElement(ide_evento, "procEmi").text = "1"  # 1 = Aplicativo do empregador
    etree.SubElement(ide_evento, "verProc").text = "1.0"
    
    # ideEmpregador
    ide_empregador = etree.SubElement(evt, "ideEmpregador")
    etree.SubElement(ide_empregador, "tpInsc").text = tp_insc
    etree.SubElement(ide_empregador, "nrInsc").text = nr_insc
    
    # infoExclusao
    info_exclusao = etree.SubElement(evt, "infoExclusao")
    etree.SubElement(info_exclusao, "tpEvento").text = tp_evento
    etree.SubElement(info_exclusao, "nrRecEvt").text = nr_rec_evt
    
    # ideProcTrab
    ide_proc_trab = etree.SubElement(info_exclusao, "ideProcTrab")
    # XSD TS_nrProcTrab: pattern \d{15}|\d{20} — apenas dígitos
    nr_proc_trab_limpo = ''.join(filter(str.isdigit, nr_proc_trab or ''))
    etree.SubElement(ide_proc_trab, "nrProcTrab").text = nr_proc_trab_limpo
    
    # Campos condicionais conforme tipo de evento
    if tp_evento == "S-2500" and cpf_trab:
        etree.SubElement(ide_proc_trab, "cpfTrab").text = format_cpf(cpf_trab)
    
    if tp_evento in ["S-2501", "S-2555"] and per_apur_pgto:
        etree.SubElement(ide_proc_trab, "perApurPgto").text = format_periodo(per_apur_pgto)
    
    if tp_evento == "S-2501" and ide_seq_proc:
        etree.SubElement(ide_proc_trab, "ideSeqProc").text = str(ide_seq_proc)
    
    # Converter para string XML formatada
    xml_string = etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    ).decode('utf-8')
    
    # Dados usados para referência
    dados_dict = {
        "evento_id": evento_id,
        "tp_evento": tp_evento,
        "nr_rec_evt": nr_rec_evt,
        "nr_proc_trab": nr_proc_trab,
        "cpf_trab": format_cpf(cpf_trab) if cpf_trab else None,
        "per_apur_pgto": per_apur_pgto,
        "ide_seq_proc": ide_seq_proc,
        "nrinsc_empregador_full": empregador.nrinsc if empregador else None  # CNPJ completo para cnpjEmpr
    }
    
    return xml_string, dados_dict


def generate_s2500_xml_from_tables(draft_id: int, db: Session, ide_transmissor: dict = None) -> tuple:
    """
    Gera XML S-2500 (Processo Trabalhista) a partir das tabelas normalizadas.
    Arquitetura table-centric (não depende mais do form_data JSON).
    
    Args:
        draft_id: ID do draft S-2500
        db: Sessão SQLAlchemy
        ide_transmissor: Dicionário com tpInsc e nrInsc do transmissor (opcional)
        
    Returns:
        Tupla (xml_string, dados_dict)
    """
    import uuid
    import time

    # ── Consultar tabelas normalizadas ──
    ide_evento = db.query(models.S2500IdeEvento).filter(
        models.S2500IdeEvento.draft_id == draft_id
    ).first()
    if not ide_evento:
        raise ValueError(f"S2500IdeEvento não encontrado para draft_id={draft_id}")
    
    ide_empregador = db.query(models.S2500IdeEmpregador).filter(
        models.S2500IdeEmpregador.draft_id == draft_id
    ).first()
    if not ide_empregador:
        raise ValueError(f"S2500IdeEmpregador não encontrado para draft_id={draft_id}")
    
    info_processo = db.query(models.S2500InfoProcesso).filter(
        models.S2500InfoProcesso.draft_id == draft_id
    ).first()
    if not info_processo:
        raise ValueError(f"S2500InfoProcesso não encontrado para draft_id={draft_id}")
    
    ide_trab = db.query(models.S2500IdeTrab).filter(
        models.S2500IdeTrab.draft_id == draft_id
    ).first()
    if not ide_trab:
        raise ValueError(f"S2500IdeTrab não encontrado para draft_id={draft_id}")
    
    contratos = db.query(models.S2500InfoContr).filter(
        models.S2500InfoContr.draft_id == draft_id
    ).all()

    # ── Gerar ID do evento ──
    # REGRA_VALIDA_ID_EVENTO: ID{tpInsc(1)}{nrInsc(14)}{YYYYMMDDHHMMSS(14)}{seq(5)} = 36 chars
    # nrInsc no ID: CNPJ raiz (8 dig) padded com zeros à direita até 14, ou CPF (11 dig) padded até 14
    import random as _random
    from datetime import datetime as _dt
    tp_insc = str(ide_empregador.tpInsc or '1')
    nr_insc_raw = ''.join(filter(str.isdigit, str(ide_empregador.nrInsc or '')))
    if tp_insc == '1':
        # CNPJ: usar raiz (8 dig) + 6 zeros para ID
        nr_insc = nr_insc_raw[:8].ljust(14, '0')
    else:
        # CPF: usar 11 dig + 3 zeros para ID
        nr_insc = nr_insc_raw[:11].ljust(14, '0')
    timestamp_id = _dt.now().strftime('%Y%m%d%H%M%S')  # 14 dígitos
    seq = str(_random.randint(10000, 99999))  # 5 dígitos
    evento_id = f"ID{tp_insc}{nr_insc}{timestamp_id}{seq}"

    # ── Namespace ──
    nsmap = {
        None: "http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00"
    }

    # ── Estrutura XML ──
    root = etree.Element("eSocial", nsmap=nsmap)
    evt_proc_trab = etree.SubElement(root, "evtProcTrab", Id=evento_id)

    # ideEvento
    ide_evt = etree.SubElement(evt_proc_trab, "ideEvento")
    etree.SubElement(ide_evt, "indRetif").text = ide_evento.indRetif or "1"
    if ide_evento.indRetif == "2" and ide_evento.nrRecibo:
        etree.SubElement(ide_evt, "nrRecibo").text = ide_evento.nrRecibo
    etree.SubElement(ide_evt, "tpAmb").text = ide_evento.tpAmb or "2"
    etree.SubElement(ide_evt, "procEmi").text = ide_evento.procEmi or "1"
    etree.SubElement(ide_evt, "verProc").text = ide_evento.verProc or "1.0"

    # ideEmpregador
    ide_emp = etree.SubElement(evt_proc_trab, "ideEmpregador")
    emp_tp_insc = ide_empregador.tpInsc or "1"
    etree.SubElement(ide_emp, "tpInsc").text = emp_tp_insc
    # Formatar nrInsc conforme tipo: 1=CNPJ(raiz 8dig), 2=CPF(11dig)
    # REGRA eSocial: ideEmpregador.nrInsc deve usar CNPJ raiz (8 dígitos) para empregadores não-públicos
    # Deve coincidir com o nrInsc registrado no S-1000
    if emp_tp_insc == "2":
        etree.SubElement(ide_emp, "nrInsc").text = format_cpf(ide_empregador.nrInsc or "")
    else:
        etree.SubElement(ide_emp, "nrInsc").text = format_cnpj_raiz(ide_empregador.nrInsc or "")

    # ideResp (condicional - XSD: O se tpContr=8, OC se tpContr=6, N nos demais)
    # REGRA: nrInsc do ideResp DEVE ser diferente do nrInsc do ideEmpregador
    if ide_empregador.ideResp_tpInsc and ide_empregador.ideResp_nrInsc:
        resp_nr_clean = (ide_empregador.ideResp_nrInsc or "").replace(".", "").replace("/", "").replace("-", "")
        emp_nr_clean = (ide_empregador.nrInsc or "").replace(".", "").replace("/", "").replace("-", "")
        # Verificar se contratos permitem ideResp (tpContr=6 ou 8)
        tp_contrs = [c.tpContr for c in contratos if c.tpContr]
        ideResp_permitido = any(tp in ["6", "8"] for tp in tp_contrs)
        # Só incluir se CNPJ/CPF for DIFERENTE do empregador E tpContr permitir
        if resp_nr_clean != emp_nr_clean and ideResp_permitido:
            ide_resp = etree.SubElement(ide_emp, "ideResp")
            etree.SubElement(ide_resp, "tpInsc").text = ide_empregador.ideResp_tpInsc
            etree.SubElement(ide_resp, "nrInsc").text = format_cnpj(ide_empregador.ideResp_nrInsc)
        elif resp_nr_clean == emp_nr_clean:
            logging.warning(f"ideResp ignorado: nrInsc ({resp_nr_clean[:6]}***) é igual ao ideEmpregador")
        elif not ideResp_permitido:
            logging.warning(f"ideResp ignorado: tpContr={tp_contrs} não permite ideResp (apenas 6 ou 8)")

    # infoProcesso
    info_proc = etree.SubElement(evt_proc_trab, "infoProcesso")
    etree.SubElement(info_proc, "origem").text = info_processo.origem or "1"
    nr_proc_raw = (info_processo.nrProcTrab or "").replace("-", "").replace(".", "")
    etree.SubElement(info_proc, "nrProcTrab").text = nr_proc_raw
    if info_processo.obsProcTrab:
        etree.SubElement(info_proc, "obsProcTrab").text = info_processo.obsProcTrab

    # dadosCompl → infoProcJud (se origem=1) — OBRIGATÓRIO pelo XSD
    if info_processo.origem == "1":
        dados_compl = etree.SubElement(info_proc, "dadosCompl")
        info_proc_jud = etree.SubElement(dados_compl, "infoProcJud")
        if info_processo.dtSent:
            etree.SubElement(info_proc_jud, "dtSent").text = format_data(info_processo.dtSent)
        if info_processo.ufVara:
            etree.SubElement(info_proc_jud, "ufVara").text = info_processo.ufVara
        if info_processo.codMunic:
            etree.SubElement(info_proc_jud, "codMunic").text = str(info_processo.codMunic)
        if info_processo.idVara:
            # idVara é xs:integer no XSD — sem leading zeros
            etree.SubElement(info_proc_jud, "idVara").text = str(int(str(info_processo.idVara)))

    # dadosCompl → infoCCP (se origem=2) — OBRIGATÓRIO pelo XSD
    elif info_processo.origem == "2":
        dados_compl = etree.SubElement(info_proc, "dadosCompl")
        info_ccp = etree.SubElement(dados_compl, "infoCCP")
        if info_processo.dtCCP:
            etree.SubElement(info_ccp, "dtCCP").text = format_data(info_processo.dtCCP)
        if info_processo.tpCCP:
            etree.SubElement(info_ccp, "tpCCP").text = info_processo.tpCCP
        if info_processo.cnpjCCP:
            etree.SubElement(info_ccp, "cnpjCCP").text = format_cnpj(info_processo.cnpjCCP)

    # ideTrab
    ide_trab_elem = etree.SubElement(evt_proc_trab, "ideTrab")
    etree.SubElement(ide_trab_elem, "cpfTrab").text = format_cpf(ide_trab.cpfTrab or "")

    # nmTrab e dtNascto: XSD = O se NÃO existir contrato com indContr=S, N nos demais
    tem_contrato_existente = any(c.indContr == "S" for c in contratos)
    if not tem_contrato_existente:
        if ide_trab.nmTrab:
            etree.SubElement(ide_trab_elem, "nmTrab").text = ide_trab.nmTrab
        if ide_trab.dtNascto:
            etree.SubElement(ide_trab_elem, "dtNascto").text = format_data(ide_trab.dtNascto)

    # infoContr (filhos de ideTrab)
    for contr in contratos:
        info_contr_elem = etree.SubElement(ide_trab_elem, "infoContr")
        etree.SubElement(info_contr_elem, "tpContr").text = contr.tpContr or "1"
        etree.SubElement(info_contr_elem, "indContr").text = contr.indContr or "S"

        # dtAdmOrig: XSD = O se tpContr=[2,4], N nos demais
        if contr.dtAdmOrig and contr.tpContr in ["2", "4"]:
            etree.SubElement(info_contr_elem, "dtAdmOrig").text = format_data(contr.dtAdmOrig)
        # indReint: XSD = O se tpContr≠6 E indContr=S, N nos demais
        if contr.indReint and contr.tpContr != "6" and contr.indContr == "S":
            etree.SubElement(info_contr_elem, "indReint").text = contr.indReint
        if contr.indCateg:
            etree.SubElement(info_contr_elem, "indCateg").text = contr.indCateg
        if contr.indNatAtiv:
            etree.SubElement(info_contr_elem, "indNatAtiv").text = contr.indNatAtiv
        if contr.indMotDeslig:
            etree.SubElement(info_contr_elem, "indMotDeslig").text = contr.indMotDeslig
        # matricula: XSD diz incluir tanto para indContr=S quanto indContr=N
        # "Se indContr=N, deve ser criada uma matrícula para o trabalhador"
        # "Se indContr=S, deve corresponder à matrícula existente no RET"
        # Não informar somente no caso de TSVE cadastrado em versão anterior a S-1.0
        if contr.matricula:
            etree.SubElement(info_contr_elem, "matricula").text = contr.matricula
        # codCateg: XSD = obrigatório e EXCLUSIVO se indContr=N OU matricula não preenchido
        if contr.codCateg and (contr.indContr == "N" or not contr.matricula):
            etree.SubElement(info_contr_elem, "codCateg").text = str(contr.codCateg)
        # dtInicio: XSD = obrigatório e EXCLUSIVO se (tpContr=6 E indContr=N) OU matricula não preenchido
        if contr.dtInicio and ((contr.tpContr == "6" and contr.indContr == "N") or not contr.matricula):
            etree.SubElement(info_contr_elem, "dtInicio").text = format_data(contr.dtInicio)

        # infoCompl — CONDICAO_GRUPO: O (se indContr=N); N (nos demais casos)
        # XSD: NÃO incluir infoCompl quando indContr=S
        has_remuneracoes = hasattr(contr, 'remuneracoes') and contr.remuneracoes
        has_info_vinc = contr.tpRegTrab or contr.tpRegPrev or contr.dtAdm
        if contr.indContr == "N" and (contr.codCBO or contr.natAtividade or has_remuneracoes or has_info_vinc):
            info_compl = etree.SubElement(info_contr_elem, "infoCompl")
            if contr.codCBO:
                etree.SubElement(info_compl, "codCBO").text = contr.codCBO
            if contr.natAtividade:
                etree.SubElement(info_compl, "natAtividade").text = contr.natAtividade

            # remuneracao (0-99) — XSD: entre natAtividade e infoVinc
            # OBRIGATÓRIO se tpContr≠6 E tpRegTrab=1 (CLT) OU codCateg in [721,722,771]
            if has_remuneracoes:
                for remun in contr.remuneracoes:
                    remun_elem = etree.SubElement(info_compl, "remuneracao")
                    etree.SubElement(remun_elem, "dtRemun").text = format_data(remun.dtRemun)
                    etree.SubElement(remun_elem, "vrSalFx").text = format_decimal_optional(remun.vrSalFx) or "0.00"
                    etree.SubElement(remun_elem, "undSalFixo").text = remun.undSalFixo or "5"
                    if remun.dscSalVar and remun.undSalFixo in ("6", "7"):
                        etree.SubElement(remun_elem, "dscSalVar").text = remun.dscSalVar

            # infoVinc (condicional - dentro de infoCompl)
            if has_info_vinc:
                info_vinc = etree.SubElement(info_compl, "infoVinc")
                if contr.tpRegTrab:
                    etree.SubElement(info_vinc, "tpRegTrab").text = contr.tpRegTrab
                if contr.tpRegPrev:
                    etree.SubElement(info_vinc, "tpRegPrev").text = contr.tpRegPrev
                if contr.dtAdm:
                    etree.SubElement(info_vinc, "dtAdm").text = format_data(contr.dtAdm)
                if contr.tmpParc:
                    etree.SubElement(info_vinc, "tmpParc").text = contr.tmpParc

                # duracao (condicional)
                if contr.dur_tpContr:
                    duracao = etree.SubElement(info_vinc, "duracao")
                    etree.SubElement(duracao, "tpContr").text = contr.dur_tpContr
                    if contr.dur_dtTerm:
                        etree.SubElement(duracao, "dtTerm").text = format_data(contr.dur_dtTerm)
                    if contr.dur_clauAssec:
                        etree.SubElement(duracao, "clauAssec").text = contr.dur_clauAssec
                    if contr.dur_objDet:
                        etree.SubElement(duracao, "objDet").text = contr.dur_objDet

                # observacoes (0-99) — XSD: entre duracao e sucessaoVinc
                if contr.observacoes:
                    import json as _json_obs
                    obs_list = _json_obs.loads(contr.observacoes) if isinstance(contr.observacoes, str) else contr.observacoes
                    for obs in obs_list:
                        obs_text = obs.get("observacao", "") if isinstance(obs, dict) else str(obs)
                        if obs_text:
                            obs_elem = etree.SubElement(info_vinc, "observacoes")
                            etree.SubElement(obs_elem, "observacao").text = obs_text[:999]

                # sucessaoVinc (opcional)
                if contr.sucessaoVinc_tpInsc or contr.sucessaoVinc_nrInsc:
                    suces_elem = etree.SubElement(info_vinc, "sucessaoVinc")
                    if contr.sucessaoVinc_tpInsc:
                        etree.SubElement(suces_elem, "tpInsc").text = contr.sucessaoVinc_tpInsc
                    if contr.sucessaoVinc_nrInsc:
                        etree.SubElement(suces_elem, "nrInsc").text = ''.join(filter(str.isdigit, contr.sucessaoVinc_nrInsc))
                    if contr.sucessaoVinc_matricAnt:
                        etree.SubElement(suces_elem, "matricAnt").text = contr.sucessaoVinc_matricAnt
                    # XSD usa dtTransf, frontend armazena como dtAdm
                    if contr.sucessaoVinc_dtAdm:
                        etree.SubElement(suces_elem, "dtTransf").text = format_data(contr.sucessaoVinc_dtAdm)

                # infoDeslig (condicional)
                if contr.dtDeslig:
                    info_deslig = etree.SubElement(info_vinc, "infoDeslig")
                    etree.SubElement(info_deslig, "dtDeslig").text = format_data(contr.dtDeslig)
                    if contr.mtvDeslig:
                        etree.SubElement(info_deslig, "mtvDeslig").text = contr.mtvDeslig
                    if contr.dtProjFimAPI:
                        etree.SubElement(info_deslig, "dtProjFimAPI").text = format_data(contr.dtProjFimAPI)
                    if contr.pensAlim:
                        etree.SubElement(info_deslig, "pensAlim").text = contr.pensAlim
                    if contr.percAliment:
                        etree.SubElement(info_deslig, "percAliment").text = format_decimal_optional(contr.percAliment) or contr.percAliment
                    if contr.vrAlim:
                        etree.SubElement(info_deslig, "vrAlim").text = format_decimal_optional(contr.vrAlim) or contr.vrAlim

            # infoTerm (XSD: se tpContr=6, dentro de infoCompl, irmão de infoVinc)
            if contr.infoTerm_dtTerm and contr.tpContr == "6":
                info_term_elem = etree.SubElement(info_compl, "infoTerm")
                etree.SubElement(info_term_elem, "dtTerm").text = format_data(contr.infoTerm_dtTerm)
                if contr.infoTerm_mtvDesligTSV:
                    etree.SubElement(info_term_elem, "mtvDesligTSV").text = contr.infoTerm_mtvDesligTSV

        # mudCategAtiv (0-99) — XSD: dentro de infoContr, entre infoCompl e unicContr
        if contr.mudCategAtiv:
            import json as _json_mud
            mud_list = _json_mud.loads(contr.mudCategAtiv) if isinstance(contr.mudCategAtiv, str) else contr.mudCategAtiv
            for mud in mud_list:
                if not mud:
                    continue
                mud_elem = etree.SubElement(info_contr_elem, "mudCategAtiv")
                if mud.get("codCateg"):
                    etree.SubElement(mud_elem, "codCateg").text = str(mud["codCateg"])
                if mud.get("natAtividade"):
                    etree.SubElement(mud_elem, "natAtividade").text = str(mud["natAtividade"])
                if mud.get("dtMudCategAtiv"):
                    etree.SubElement(mud_elem, "dtMudCategAtiv").text = format_data(mud["dtMudCategAtiv"])

        # unicContr (0-99) — XSD: dentro de infoContr, entre mudCategAtiv e ideEstab
        if contr.unicContr:
            import json as _json_unic
            unic_list = _json_unic.loads(contr.unicContr) if isinstance(contr.unicContr, str) else contr.unicContr
            for unic in unic_list:
                if not unic:
                    continue
                unic_elem = etree.SubElement(info_contr_elem, "unicContr")
                if unic.get("matUnic"):
                    etree.SubElement(unic_elem, "matUnic").text = unic["matUnic"]
                if unic.get("codCateg"):
                    etree.SubElement(unic_elem, "codCateg").text = str(unic["codCateg"])
                if unic.get("dtInicio"):
                    etree.SubElement(unic_elem, "dtInicio").text = format_data(unic["dtInicio"])

        # ideEstab (via relationship ou query)
        estab = contr.ide_estab  # relationship uselist=False
        if estab:
            ide_estab = etree.SubElement(info_contr_elem, "ideEstab")
            tp_insc_estab = estab.tpInsc or "1"
            nr_insc_estab = estab.nrInsc or ""
            nr_insc_estab = ''.join(filter(str.isdigit, nr_insc_estab))
            
            # XSD: TS_tpInsc_EstabLot só aceita 1(CNPJ), 3(CAEPF), 4(CNO) — NUNCA 2(CPF)
            # Se tpInsc=2 (PF/CPF), converter para 3 (CAEPF) com nrInsc de 14 dígitos
            if tp_insc_estab == "2":
                tp_insc_estab = "3"  # CAEPF
                if len(nr_insc_estab) == 11:
                    # CPF -> CAEPF: 9 primeiros dígitos do CPF + 00000
                    nr_insc_estab = nr_insc_estab[:9] + "00000"
                logging.info(f"ideEstab: tpInsc 2→3 (CAEPF), nrInsc={nr_insc_estab[:6]}***")
            elif tp_insc_estab == "3" and len(nr_insc_estab) == 11:
                # CPF -> CAEPF doméstico: 9 primeiros dígitos + 00000
                nr_insc_estab = nr_insc_estab[:9] + "00000"
            elif tp_insc_estab == "1":
                nr_insc_estab = format_cnpj(estab.nrInsc or "")
            
            etree.SubElement(ide_estab, "tpInsc").text = tp_insc_estab
            etree.SubElement(ide_estab, "nrInsc").text = nr_insc_estab

            # infoVlr
            info_vlr = etree.SubElement(ide_estab, "infoVlr")
            if estab.compIni:
                etree.SubElement(info_vlr, "compIni").text = format_periodo(estab.compIni)
            if estab.compFim:
                etree.SubElement(info_vlr, "compFim").text = format_periodo(estab.compFim)
            if estab.indReperc:
                etree.SubElement(info_vlr, "indReperc").text = str(estab.indReperc)
            # indenSD e indenAbono: tipo TS_sim, só aceita "S", omitir se "N"
            if estab.indenSD == "S":
                etree.SubElement(info_vlr, "indenSD").text = "S"
            if estab.indenAbono == "S":
                etree.SubElement(info_vlr, "indenAbono").text = "S"

            # abono (JSON array)
            if estab.abono:
                import json as _json
                try:
                    abonos_list = _json.loads(estab.abono)
                    for abono_item in abonos_list:
                        if isinstance(abono_item, dict):
                            abono_elem = etree.SubElement(info_vlr, "abono")
                            if abono_item.get("anoBase"):
                                etree.SubElement(abono_elem, "anoBase").text = str(abono_item["anoBase"])
                except (ValueError, TypeError):
                    pass

            # idePeriodo (filhos do contrato)
            periodos = contr.periodos  # relationship
            for per in periodos:
                ide_periodo = etree.SubElement(info_vlr, "idePeriodo")
                etree.SubElement(ide_periodo, "perRef").text = format_periodo(per.perRef or "")

                # baseCalculo
                bc_mensal_val = format_decimal_optional(per.vrBcCpMensal)
                bc_cp13_val = format_decimal_optional(per.vrBcCp13)

                # Sempre gerar <baseCalculo> com vrBcCpMensal (obrigatório no XSD)
                base_calculo = etree.SubElement(ide_periodo, "baseCalculo")
                etree.SubElement(base_calculo, "vrBcCpMensal").text = bc_mensal_val or "0.00"
                if bc_cp13_val:
                    etree.SubElement(base_calculo, "vrBcCp13").text = bc_cp13_val
                # NOTA: vrInss e vrInss13 NÃO pertencem ao XSD S-2500 baseCalculo.
                # São armazenados nas tabelas para uso no fluxo S-2500→S-2501.

                # infoAgNocivo - OBRIGATÓRIO se codCateg em [1XX, 2XX, 3XX, 731, 734, 738]
                # EXCEÇÃO: codCateg=104 (doméstico) → N (empregado doméstico não tem exposição a agentes nocivos)
                # grauExp: 1=Não enseja, 2=FAE15_12%, 3=FAE20_09%, 4=FAE25_06%
                cod_categ_str = str(contr.codCateg or "")
                categ_requer_ag_nocivo = (
                    (cod_categ_str.startswith("1") or 
                     cod_categ_str.startswith("2") or 
                     cod_categ_str.startswith("3") or 
                     cod_categ_str in ["731", "734", "738"])
                    and cod_categ_str != "104"  # Doméstico: NUNCA incluir infoAgNocivo
                )
                grau_exp_val = str(per.infoAgNocivo) if per.infoAgNocivo else None
                if categ_requer_ag_nocivo:
                    # Se não tem valor definido, usar grauExp=1 (Não enseja aposentadoria especial)
                    info_ag_nocivo = etree.SubElement(base_calculo, "infoAgNocivo")
                    etree.SubElement(info_ag_nocivo, "grauExp").text = grau_exp_val or "1"
                elif grau_exp_val and grau_exp_val in ["2", "3", "4"]:
                    # Outras categorias com exposição > 1
                    info_ag_nocivo = etree.SubElement(base_calculo, "infoAgNocivo")
                    etree.SubElement(info_ag_nocivo, "grauExp").text = grau_exp_val

                # baseMudCateg (condicional)
                if per.vrBcCPrev:
                    bc_cprev_val = format_decimal_optional(per.vrBcCPrev)
                    if bc_cprev_val:
                        base_mud = etree.SubElement(base_calculo, "baseMudCateg")
                        etree.SubElement(base_mud, "vrBcCPrev").text = bc_cprev_val

                # infoFGTS (condicional - só se tiver pelo menos um valor)
                fgts_proc = format_decimal_optional(per.vrBcFGTSProcTrab)
                fgts_sefip = format_decimal_optional(per.vrBcFGTSSefip)
                fgts_dec = format_decimal_optional(per.vrBcFGTSDecAnt)

                if fgts_proc or fgts_sefip or fgts_dec:
                    info_fgts = etree.SubElement(ide_periodo, "infoFGTS")
                    if fgts_proc:
                        etree.SubElement(info_fgts, "vrBcFGTSProcTrab").text = fgts_proc
                    if fgts_sefip:
                        etree.SubElement(info_fgts, "vrBcFGTSSefip").text = fgts_sefip
                    if fgts_dec:
                        etree.SubElement(info_fgts, "vrBcFGTSDecAnt").text = fgts_dec

                # infoInterm (0-31) — dias trabalhados para intermitentes (codCateg=111)
                if per.infoInterm:
                    import json as _json_interm
                    interm_list = _json_interm.loads(per.infoInterm) if isinstance(per.infoInterm, str) else per.infoInterm
                    for interm in interm_list:
                        if not interm:
                            continue
                        interm_elem = etree.SubElement(ide_periodo, "infoInterm")
                        if interm.get("dia"):
                            etree.SubElement(interm_elem, "dia").text = str(interm["dia"])

    # ── Gerar string XML ──
    xml_string = etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    ).decode('utf-8')

    # ── Dados para referência ──
    dados_dict = {
        "evento_id": evento_id,
        "cpf_trab": format_cpf(ide_trab.cpfTrab or ""),
        "nr_proc_trab": info_processo.nrProcTrab or "",
        "nm_trab": ide_trab.nmTrab or ""
    }

    return xml_string, dados_dict


def generate_s2500_xml_from_draft(draft_data: dict, ide_transmissor: dict = None) -> tuple:
    """
    DEPRECATED — Gerava XML S-2500 a partir do JSON blob (form_data).
    Use generate_s2500_xml_from_tables() que lê dados das tabelas normalizadas.
    
    Mantido como referência — NÃO é chamado por nenhum endpoint.
    
    Args:
        draft_data: Dicionário com formData do rascunho
        ide_transmissor: Dicionário com tpInsc e nrInsc do transmissor (opcional)
        
    Returns:
        Tupla (xml_string, dados_dict)
    """
    from datetime import datetime
    import uuid
    
    # Extrair dados do formData
    form_data = draft_data.get("formData", {})
    ide_evento = form_data.get("ideEvento", {})
    ide_empregador = form_data.get("ideEmpregador", {})
    info_processo = form_data.get("infoProcesso", {})
    ide_trab = form_data.get("ideTrab", {})
    info_contr = form_data.get("infoContr", {})
    
    # REGRA_VALIDA_ID_EVENTO: ID{tpInsc(1)}{nrInsc(14)}{YYYYMMDDHHMMSS(14)}{seq(5)} = 36 chars
    # nrInsc no ID: CNPJ raiz (8 dig) padded com zeros à direita até 14
    import random as _random
    tp_insc = str(ide_empregador.get('tpInsc', '1'))
    nr_insc_raw = ''.join(filter(str.isdigit, str(ide_empregador.get('nrInsc', ''))))
    if tp_insc == '1':
        nr_insc = nr_insc_raw[:8].ljust(14, '0')
    else:
        nr_insc = nr_insc_raw[:11].ljust(14, '0')
    timestamp_id = datetime.now().strftime('%Y%m%d%H%M%S')  # 14 dígitos
    seq = str(_random.randint(10000, 99999))  # 5 dígitos
    evento_id = f"ID{tp_insc}{nr_insc}{timestamp_id}{seq}"
    
    # Criar namespace (versão S_01_03_00 conforme XSD oficial)
    nsmap = {
        None: "http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00"
    }
    
    # Criar estrutura XML
    root = etree.Element("eSocial", nsmap=nsmap)
    evt_proc_trab = etree.SubElement(root, "evtProcTrab", Id=evento_id)
    
    # ideEvento
    ide_evt = etree.SubElement(evt_proc_trab, "ideEvento")
    etree.SubElement(ide_evt, "indRetif").text = ide_evento.get("indRetif", "1")
    etree.SubElement(ide_evt, "tpAmb").text = ide_evento.get("tpAmb", "2")
    etree.SubElement(ide_evt, "procEmi").text = ide_evento.get("procEmi", "1")
    etree.SubElement(ide_evt, "verProc").text = ide_evento.get("verProc", "1.0")
    
    # ideEmpregador - CNPJ raiz (8 dígitos) para empregadores não-públicos
    ide_emp = etree.SubElement(evt_proc_trab, "ideEmpregador")
    tp_insc_emp = ide_empregador.get("tpInsc", "1")
    etree.SubElement(ide_emp, "tpInsc").text = tp_insc_emp
    
    # Formatar nrInsc conforme tipo de inscrição
    # REGRA eSocial: ideEmpregador.nrInsc = CNPJ raiz (8 dígitos) para coincidir com S-1000
    cnpj_original = ide_empregador.get("nrInsc", "")
    if tp_insc_emp == "2":
        # CPF: manter 11 dígitos
        nr_insc_formatado = format_cpf(cnpj_original)
        print(f"🔍 DEBUG xml_generator: ideEmpregador tpInsc=2 (CPF), nrInsc={nr_insc_formatado}")
    else:
        # CNPJ: usar raiz (8 dígitos) - DEVE coincidir com S-1000
        nr_insc_formatado = format_cnpj_raiz(cnpj_original)
        print(f"🔍 DEBUG xml_generator: ideEmpregador tpInsc={tp_insc_emp} (CNPJ raiz), nrInsc={nr_insc_formatado}")
    
    etree.SubElement(ide_emp, "nrInsc").text = nr_insc_formatado
    
    # infoProcesso
    info_proc = etree.SubElement(evt_proc_trab, "infoProcesso")
    etree.SubElement(info_proc, "origem").text = info_processo.get("origem", "1")
    # nrProcTrab: remover formatação (hífens, pontos) - enviar só números
    nr_proc_raw = info_processo.get("nrProcTrab", "").replace("-", "").replace(".", "")
    etree.SubElement(info_proc, "nrProcTrab").text = nr_proc_raw
    
    # dadosCompl -> infoProcJud
    if "dadosCompl" in info_processo and "infoProcJud" in info_processo["dadosCompl"] and info_processo["dadosCompl"]["infoProcJud"]:
        dados_compl = etree.SubElement(info_proc, "dadosCompl")
        info_proc_jud_data = info_processo["dadosCompl"]["infoProcJud"]
        info_proc_jud = etree.SubElement(dados_compl, "infoProcJud")
        
        if "dtSent" in info_proc_jud_data:
            etree.SubElement(info_proc_jud, "dtSent").text = info_proc_jud_data["dtSent"]
        if "ufVara" in info_proc_jud_data:
            etree.SubElement(info_proc_jud, "ufVara").text = info_proc_jud_data["ufVara"]
        if "codMunic" in info_proc_jud_data:
            etree.SubElement(info_proc_jud, "codMunic").text = str(info_proc_jud_data["codMunic"])
        if "idVara" in info_proc_jud_data:
            # Garantir 4 dígitos com zeros à esquerda
            id_vara_value = str(info_proc_jud_data["idVara"]).zfill(4)
            etree.SubElement(info_proc_jud, "idVara").text = id_vara_value
        
        # NOTA: tpTrib NÃO pertence a infoProcJud no XSD S-2500 (evtProcTrab).
        # Ele pertence a infoProcRet no S-2501 (evtContProc). Removido daqui.
    
    # ideTrab
    ide_trab_elem = etree.SubElement(evt_proc_trab, "ideTrab")
    etree.SubElement(ide_trab_elem, "cpfTrab").text = format_cpf(ide_trab.get("cpfTrab", ""))
    
    if "nmTrab" in ide_trab:
        etree.SubElement(ide_trab_elem, "nmTrab").text = ide_trab["nmTrab"]
    if "dtNascto" in ide_trab:
        # Converter data de DDMMYYYY para YYYY-MM-DD
        etree.SubElement(ide_trab_elem, "dtNascto").text = format_data(ide_trab["dtNascto"])
    # ideSeqTrab NÃO incluído - campo opcional e causa erro quando indContr='S'
    
    # infoContr - DEVE SER FILHO DE ideTrab (não de evt_proc_trab)
    if info_contr:
        info_contr_elem = etree.SubElement(ide_trab_elem, "infoContr")
        etree.SubElement(info_contr_elem, "tpContr").text = info_contr.get("tpContr", "1")
        etree.SubElement(info_contr_elem, "indContr").text = info_contr.get("indContr", "S")
        
        if "dtAdmOrig" in info_contr:
            # Converter data de DDMMYYYY para YYYY-MM-DD
            etree.SubElement(info_contr_elem, "dtAdmOrig").text = format_data(info_contr["dtAdmOrig"])
        if "indReint" in info_contr:
            etree.SubElement(info_contr_elem, "indReint").text = info_contr["indReint"]
        if "indCateg" in info_contr:
            etree.SubElement(info_contr_elem, "indCateg").text = info_contr["indCateg"]
        if "indNatAtiv" in info_contr:
            etree.SubElement(info_contr_elem, "indNatAtiv").text = info_contr["indNatAtiv"]
        if "indMotDeslig" in info_contr:
            etree.SubElement(info_contr_elem, "indMotDeslig").text = info_contr["indMotDeslig"]
        if "indUnic" in info_contr:
            etree.SubElement(info_contr_elem, "indUnic").text = info_contr["indUnic"]
        if "matricula" in info_contr:
            etree.SubElement(info_contr_elem, "matricula").text = info_contr["matricula"]
        if "codCateg" in info_contr:
            etree.SubElement(info_contr_elem, "codCateg").text = str(info_contr["codCateg"])
        
        # dtInicio é CONDICIONAL - só incluir quando:
        # 1. indReint = 'S' (reintegração) - OBRIGATÓRIO
        # 2. tpContr = '9' (unificação de contratos) - OBRIGATÓRIO
        # Em outros casos, NÃO deve ser enviado
        if "dtInicio" in info_contr and info_contr["dtInicio"]:
            ind_reint = info_contr.get("indReint", "N")
            tp_contr = info_contr.get("tpContr", "1")
            
            # Só incluir se for reintegração (S) OU unificação de contratos (9)
            if ind_reint == "S" or tp_contr == "9":
                # Converter data de DDMMYYYY para YYYY-MM-DD
                etree.SubElement(info_contr_elem, "dtInicio").text = format_data(info_contr["dtInicio"])
        
        # ideEstab
        if "ideEstab" in info_contr and info_contr["ideEstab"]:
            ide_estab_data = info_contr["ideEstab"]
            ide_estab = etree.SubElement(info_contr_elem, "ideEstab")
            tp_insc_estab = ide_estab_data.get("tpInsc", "1")
            etree.SubElement(ide_estab, "tpInsc").text = tp_insc_estab
            # Formatar nrInsc conforme tipo: 1=CNPJ(14dig), 3=CAEPF(14dig), 4=CNO(12dig)
            nr_insc_estab = ''.join(filter(str.isdigit, ide_estab_data.get("nrInsc", "")))
            if tp_insc_estab == "3" and len(nr_insc_estab) == 11:
                # CPF -> CAEPF doméstico: 9 primeiros dígitos + 00000
                nr_insc_estab = nr_insc_estab[:9] + "00000"
            elif tp_insc_estab == "1":
                nr_insc_estab = format_cnpj(ide_estab_data.get("nrInsc", ""))
            etree.SubElement(ide_estab, "nrInsc").text = nr_insc_estab
            
            # infoVlr
            if "infoVlr" in ide_estab_data and ide_estab_data["infoVlr"]:
                info_vlr_data = ide_estab_data["infoVlr"]
                info_vlr = etree.SubElement(ide_estab, "infoVlr")
                
                if "compIni" in info_vlr_data:
                    etree.SubElement(info_vlr, "compIni").text = format_periodo(info_vlr_data["compIni"])
                if "compFim" in info_vlr_data:
                    etree.SubElement(info_vlr, "compFim").text = format_periodo(info_vlr_data["compFim"])
                if "indReperc" in info_vlr_data:
                    etree.SubElement(info_vlr, "indReperc").text = str(info_vlr_data["indReperc"])
                # indenSD e indenAbono são tipo TS_sim - só aceita "S", omitir se "N"
                if info_vlr_data.get("indenSD") == "S":
                    etree.SubElement(info_vlr, "indenSD").text = "S"
                if info_vlr_data.get("indenAbono") == "S":
                    etree.SubElement(info_vlr, "indenAbono").text = "S"
                
                # idePeriodo
                if "idePeriodo" in info_vlr_data:
                    for periodo_data in info_vlr_data["idePeriodo"]:
                        ide_periodo = etree.SubElement(info_vlr, "idePeriodo")
                        
                        if "perRef" in periodo_data:
                            etree.SubElement(ide_periodo, "perRef").text = format_periodo(periodo_data["perRef"])
                        
                        # baseCalculo (S-2500 usa baseCalculo, não basesCp!)
                        if "baseCalculo" in periodo_data and periodo_data["baseCalculo"]:
                            base_calculo_data = periodo_data["baseCalculo"]
                            
                            # Verificar se há pelo menos um valor numérico válido
                            bc_mensal_val = format_decimal_optional(base_calculo_data.get("vrBcCpMensal"))
                            bc_cp13_val = format_decimal_optional(base_calculo_data.get("vrBcCp13"))
                            
                            # Sempre criar <baseCalculo> com vrBcCpMensal (obrigatório no XSD quando idePeriodo existe)
                            base_calculo = etree.SubElement(ide_periodo, "baseCalculo")
                            
                            # vrBcCpMensal - OBRIGATÓRIO (sempre incluir, usar 0.00 se vazio)
                            etree.SubElement(base_calculo, "vrBcCpMensal").text = bc_mensal_val or "0.00"
                            
                            # vrBcCp13 - OPCIONAL (só incluir se tiver valor)
                            if bc_cp13_val:
                                etree.SubElement(base_calculo, "vrBcCp13").text = bc_cp13_val
                            
                            # infoAgNocivo - CONDICIONAL (apenas se grauExp > 1)
                            if "infoAgNocivo" in base_calculo_data and base_calculo_data["infoAgNocivo"]:
                                grau_exp_value = str(base_calculo_data["infoAgNocivo"].get("grauExp", "1"))
                                if grau_exp_value in ["2", "3", "4"]:
                                    info_ag_nocivo = etree.SubElement(base_calculo, "infoAgNocivo")
                                    etree.SubElement(info_ag_nocivo, "grauExp").text = grau_exp_value
                        else:
                            # Período sem baseCalculo: gerar com vrBcCpMensal=0.00 (obrigatório no XSD)
                            base_calculo = etree.SubElement(ide_periodo, "baseCalculo")
                            etree.SubElement(base_calculo, "vrBcCpMensal").text = "0.00"
                        
                        # infoFGTS - OPCIONAL (só incluir se tiver pelo menos um valor)
                        if "infoFGTS" in periodo_data and periodo_data["infoFGTS"]:
                            info_fgts_data = periodo_data["infoFGTS"]
                            
                            fgts_proc = format_decimal_optional(info_fgts_data.get("vrBcFGTSProcTrab"))
                            fgts_sefip = format_decimal_optional(info_fgts_data.get("vrBcFGTSSefip"))
                            fgts_dec = format_decimal_optional(info_fgts_data.get("vrBcFGTSDecAnt"))
                            
                            # Só criar <infoFGTS> se tiver pelo menos um valor
                            if fgts_proc or fgts_sefip or fgts_dec:
                                info_fgts = etree.SubElement(ide_periodo, "infoFGTS")
                                
                                if fgts_proc:
                                    etree.SubElement(info_fgts, "vrBcFGTSProcTrab").text = fgts_proc
                                if fgts_sefip:
                                    etree.SubElement(info_fgts, "vrBcFGTSSefip").text = fgts_sefip
                                if fgts_dec:
                                    etree.SubElement(info_fgts, "vrBcFGTSDecAnt").text = fgts_dec
    
    # Gerar string XML
    xml_string = etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    ).decode('utf-8')
    
    # Dados para referência
    dados_dict = {
        "evento_id": evento_id,
        "cpf_trab": format_cpf(ide_trab.get("cpfTrab", "")),
        "nr_proc_trab": info_processo.get("nrProcTrab", ""),
        "nm_trab": ide_trab.get("nmTrab", "")
    }
    
    return xml_string, dados_dict
