"""
Service para geração de relatórios em formato CSV

Exporta dados de correção monetária em CSV para importação em sistemas financeiros
"""

import logging
from sqlalchemy.orm import Session, joinedload
from models import (
    EvtContProc, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, IdeTrab, S2500Draft
)
import csv
import json as _json
from io import StringIO
from decimal import Decimal

logger = logging.getLogger(__name__)


def formatar_cnpj(cnpj: str) -> str:
    """Formata CNPJ para XX.XXX.XXX/XXXX-XX"""
    if not cnpj or len(cnpj) < 14:
        return cnpj or ''
    cnpj_limpo = ''.join(filter(str.isdigit, cnpj))
    return f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:14]}"


def formatar_cpf(cpf: str) -> str:
    """Formata CPF para XXX.XXX.XXX-XX"""
    if not cpf or len(cpf) < 11:
        return cpf or ''
    cpf_limpo = ''.join(filter(str.isdigit, cpf))
    return f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:11]}"


def gerar_relatorio_csv(db: Session, evt_cont_proc_id: int) -> str:
    """
    Gera relatório CSV de correção monetária
    
    Args:
        db: Sessão do banco de dados
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        String com conteúdo CSV (UTF-8 com BOM)
    """
    # Buscar dados com eager loading
    processo = db.query(EvtContProc).options(
        joinedload(EvtContProc.ideEmpregador)
    ).filter(EvtContProc.id == evt_cont_proc_id).first()
    
    calc_auto100 = db.query(CalcAuto100Correc).filter(
        CalcAuto100Correc.evt_cont_proc_id == evt_cont_proc_id
    ).first()
    
    if not processo or not calc_auto100:
        raise ValueError("Processo ou cálculo não encontrado")
    
    # Buscar detalhes ordenados CRONOLOGICAMENTE
    from sqlalchemy import func
    detalhes = db.query(CalcAuto100CorrecDetalhe).filter(
        CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_auto100.id
    ).order_by(
        # Ordenação cronológica: converter MM/YYYY para YYYY-MM
        func.substr(CalcAuto100CorrecDetalhe.perRef, 4, 4) + '-' + func.substr(CalcAuto100CorrecDetalhe.perRef, 1, 2)
    ).all()
    
    # Buscar dados da empresa
    empresa = processo.ideEmpregador if processo.ideEmpregador else None
    razao_social = 'N/A'
    cnpj = 'N/A'
    
    if empresa:
        cnpj = formatar_cnpj(empresa.nrinsc) if empresa.nrinsc else 'N/A'
        
        # Tentar pegar razão social do SQLite
        if empresa.razao_social:
            razao_social = empresa.razao_social
        elif empresa.nome_fantasia:
            razao_social = empresa.nome_fantasia
        elif empresa.nome:
            razao_social = empresa.nome
        else:
            try:
                draft = db.query(S2500Draft).filter(S2500Draft.nr_proc_trab == processo.nrProcTrab).first()
                if draft and draft.form_data:
                    form_data = _json.loads(draft.form_data)
                    ide_emp = form_data.get('ideEmpregador')
                    if isinstance(ide_emp, list) and len(ide_emp) > 0:
                        ide_emp = ide_emp[0]
                    if ide_emp and isinstance(ide_emp, dict):
                        razao_social = ide_emp.get('nmRazao', ide_emp.get('nmEmpresa', 'N/A'))
            except Exception as e:
                logger.error(f"Erro ao buscar empresa no S2500Draft: {e}")
    
    # Formatar CPF
    cpf_formatado = formatar_cpf(calc_auto100.cpf) if calc_auto100.cpf else 'N/A'
    
    # Buscar nome do trabalhador
    nome_trabalhador = 'N/A'
    try:
        draft = db.query(S2500Draft).filter(S2500Draft.nr_proc_trab == processo.nrProcTrab).first()
        if draft:
            if draft.nm_trab:
                nome_trabalhador = draft.nm_trab
            elif draft.form_data:
                form_data = _json.loads(draft.form_data)
                ide_trab = form_data.get('ideTrab')
                if isinstance(ide_trab, dict):
                    nome_trabalhador = ide_trab.get('nmTrab', 'N/A')
                elif isinstance(ide_trab, list) and len(ide_trab) > 0:
                    nome_trabalhador = ide_trab[0].get('nmTrab', 'N/A')
    except Exception as e:
        logger.error(f"Erro ao buscar trabalhador: {e}")
    
    # Calcular período do processo
    periodo_processo = 'N/A'
    if detalhes:
        primeira_comp = detalhes[0].perRef
        ultima_comp = detalhes[-1].perRef
        if primeira_comp and ultima_comp:
            periodo_processo = f"{primeira_comp} a {ultima_comp}"
    
    # Criar CSV em memória
    output = StringIO()
    writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_MINIMAL)
    
    # Cabeçalho do arquivo
    writer.writerow(['RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA'])
    writer.writerow([''])
    writer.writerow(['Empresa:', razao_social])
    writer.writerow(['CNPJ:', cnpj])
    writer.writerow(['Processo:', processo.nrProcTrab])
    writer.writerow(['Nome Trabalhador:', nome_trabalhador])
    writer.writerow(['CPF Trabalhador:', cpf_formatado])
    writer.writerow(['Período Processo:', periodo_processo])
    
    # Formatar perApurPgto
    per_apuracao = 'N/A'
    if processo.perApurPgto:
        if hasattr(processo.perApurPgto, 'strftime'):
            per_apuracao = processo.perApurPgto.strftime('%m/%Y')
        else:
            per_apuracao = str(processo.perApurPgto)
    
    # Formatar calculado_em
    data_calculo = 'N/A'
    if calc_auto100.calculado_em:
        if hasattr(calc_auto100.calculado_em, 'strftime'):
            data_calculo = calc_auto100.calculado_em.strftime('%d/%m/%Y %H:%M')
        else:
            data_calculo = str(calc_auto100.calculado_em)
    
    writer.writerow(['Período Apuração/Pagamento:', per_apuracao])
    writer.writerow(['Data do Cálculo:', data_calculo])
    writer.writerow([''])
    
    # Cabeçalho da tabela de detalhes
    writer.writerow([
        'Competência',
        'Tipo Contribuição',
        'Código Receita',
        'Valor Original (R$)',
        'SELIC (%)',
        'Dias Atraso',
        'Juros SELIC (R$)',
        'Total (R$)',
        'Multa (R$)',
        'Total Geral (R$)'
    ])
    
    # Totalizadores para somar colunas
    total_original = 0
    total_juros = 0
    total_soma = 0
    total_multa = 0
    total_geral_csv = 0
    
    # Dados dos detalhes
    for det in detalhes:
        # Calcular Total = Original + Juros
        total_sem_multa = (det.vrCR_original or 0) + (det.valor_juros or 0)
        # Calcular Total Geral = Total + Multa
        total_geral = total_sem_multa + (det.valor_multa or 0)
        
        # Acumular totais
        total_original += det.vrCR_original or 0
        total_juros += det.valor_juros or 0
        total_soma += total_sem_multa
        total_multa += det.valor_multa or 0
        total_geral_csv += total_geral
        
        writer.writerow([
            det.perRef or '',
            det.tipo_contribuicao or '',
            det.codigo_receita or '',
            f"{det.vrCR_original:.2f}".replace('.', ',') if det.vrCR_original else '0,00',
            f"{det.percentual_selic:.2f}".replace('.', ',') if det.percentual_selic else '0,00',
            det.dias_atraso or 0,
            f"{det.valor_juros:.2f}".replace('.', ',') if det.valor_juros else '0,00',
            f"{total_sem_multa:.2f}".replace('.', ','),
            f"{det.valor_multa:.2f}".replace('.', ',') if det.valor_multa else '0,00',
            f"{total_geral:.2f}".replace('.', ',')
        ])
    
    # Linha de TOTAIS DAS COLUNAS
    writer.writerow([
        '',
        'TOTAL GERAL:',
        '',
        f"{total_original:.2f}".replace('.', ','),
        '',
        '',
        f"{total_juros:.2f}".replace('.', ','),
        f"{total_soma:.2f}".replace('.', ','),
        f"{total_multa:.2f}".replace('.', ','),
        f"{total_geral_csv:.2f}".replace('.', ',')
    ])
    
    # Linha em branco
    writer.writerow([''])
    
    # Resumo Previdenciário
    writer.writerow(['RESUMO PREVIDENCIÁRIO'])
    writer.writerow(['Total de Tributos:', len(detalhes)])
    writer.writerow(['Total Principal (R$):', f"{calc_auto100.total_principal:.2f}".replace('.', ',')])
    writer.writerow(['Total Juros SELIC (R$):', f"{calc_auto100.total_juros:.2f}".replace('.', ',')])
    writer.writerow(['Total (Principal + Juros) (R$):', f"{calc_auto100.total_principal + calc_auto100.total_juros:.2f}".replace('.', ',')])
    writer.writerow(['Total Multa (R$):', f"{calc_auto100.total_multa:.2f}".replace('.', ',')])
    writer.writerow(['TOTAL GERAL (R$):', f"{calc_auto100.total_atualizado:.2f}".replace('.', ',')])
    
    # Se houver parcelamento, adicionar seção
    parcelas = db.query(CalcAutoParcCorrec).filter(
        CalcAutoParcCorrec.evt_cont_proc_id == evt_cont_proc_id
    ).order_by(CalcAutoParcCorrec.parcela).all()
    
    if parcelas:
        writer.writerow([''])
        writer.writerow(['PARCELAMENTO'])
        writer.writerow([''])
        
        # Informações do cabeçalho do parcelamento
        writer.writerow(['Empresa:', razao_social])
        writer.writerow(['CNPJ:', cnpj])
        writer.writerow(['Processo:', processo.nrProcTrab])
        writer.writerow(['Nome Trabalhador:', nome_trabalhador])
        writer.writerow(['CPF Trabalhador:', cpf_formatado])
        writer.writerow(['Período Processo:', periodo_processo])
        writer.writerow(['Período Apuração/Pagamento:', per_apuracao])
        writer.writerow(['Data do Cálculo:', data_calculo])
        writer.writerow([''])
        
        writer.writerow(['Parcela', 'Vencimento', 'Valor Original (R$)', 'Juros (R$)', 'Total (R$)', 'Multa (R$)', 'Total Geral (R$)'])
        
        # Totalizadores do parcelamento
        parc_total_original = 0
        parc_total_juros = 0
        parc_total_soma = 0
        parc_total_multa = 0
        parc_total_geral = 0
        
        for parc in parcelas:
            # Calcular Total = Original + Juros
            total_sem_multa = parc.total_principal + parc.total_juros
            # Calcular Total Geral = Total + Multa
            total_geral = total_sem_multa + parc.total_multa
            
            # Acumular totais
            parc_total_original += parc.total_principal
            parc_total_juros += parc.total_juros
            parc_total_soma += total_sem_multa
            parc_total_multa += parc.total_multa
            parc_total_geral += total_geral
            
            writer.writerow([
                parc.parcela,
                parc.mesano_pagto.strftime('%m/%Y') if parc.mesano_pagto else '',
                f"{parc.total_principal:.2f}".replace('.', ','),
                f"{parc.total_juros:.2f}".replace('.', ','),
                f"{total_sem_multa:.2f}".replace('.', ','),
                f"{parc.total_multa:.2f}".replace('.', ','),
                f"{total_geral:.2f}".replace('.', ',')
            ])
        
        # Linha de TOTAIS DO PARCELAMENTO
        writer.writerow([
            '',
            'TOTAL GERAL:',
            f"{parc_total_original:.2f}".replace('.', ','),
            f"{parc_total_juros:.2f}".replace('.', ','),
            f"{parc_total_soma:.2f}".replace('.', ','),
            f"{parc_total_multa:.2f}".replace('.', ','),
            f"{parc_total_geral:.2f}".replace('.', ',')
        ])
        
        # Linha em branco
        writer.writerow([''])
        
        # Resumo do Parcelamento
        writer.writerow(['RESUMO PREVIDENCIÁRIO - PARCELAMENTO'])
        writer.writerow(['Total de Parcelas:', len(parcelas)])
        writer.writerow(['Total Principal (R$):', f"{parc_total_original:.2f}".replace('.', ',')])
        writer.writerow(['Total Juros SELIC (R$):', f"{parc_total_juros:.2f}".replace('.', ',')])
        writer.writerow(['Total (Principal + Juros) (R$):', f"{parc_total_soma:.2f}".replace('.', ',')])
        writer.writerow(['Total Multa (R$):', f"{parc_total_multa:.2f}".replace('.', ',')])
        writer.writerow(['TOTAL GERAL (R$):', f"{parc_total_geral:.2f}".replace('.', ',')])
    
    return output.getvalue()
