"""
Service para geração de relatórios em formato CSV

Exporta dados de correção monetária em CSV para importação em sistemas financeiros
"""

from sqlalchemy.orm import Session, joinedload
from models import (
    EvtContProc, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, IdeTrab
)
import csv
from io import StringIO
from decimal import Decimal
from mongodb_config import get_sync_db
import logging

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
    # Buscar dados com eager loading do relacionamento empresa
    processo = db.query(EvtContProc).options(
        joinedload(EvtContProc.ideEmpregador)
    ).filter(EvtContProc.id == evt_cont_proc_id).first()
    calc_auto100 = db.query(CalcAuto100Correc).filter(
        CalcAuto100Correc.evt_cont_proc_id == evt_cont_proc_id
    ).first()
    
    if not processo or not calc_auto100:
        raise ValueError("Processo ou cálculo não encontrado")
    
    # Buscar dados da empresa
    empresa = processo.ideEmpregador if processo.ideEmpregador else None
    razao_social = 'N/A'
    cnpj = 'N/A'
    
    if empresa:
        cnpj = formatar_cnpj(empresa.nrinsc) if empresa.nrinsc else 'N/A'
        
        if empresa.razao_social:
            razao_social = empresa.razao_social
        elif empresa.nome_fantasia:
            razao_social = empresa.nome_fantasia
        elif empresa.nome:
            razao_social = empresa.nome
        else:
            try:
                db_mongo = get_sync_db()
                s2500_collection = db_mongo['s2500_drafts']
                draft = s2500_collection.find_one({'nrProcTrab': processo.nrProcTrab})
                
                if draft and 'formData' in draft:
                    form_data = draft['formData']
                    if 'ideEmpregador' in form_data:
                        ide_emp = form_data['ideEmpregador']
                        razao_social = ide_emp.get('nmRazao', ide_emp.get('nmEmpresa', 'N/A'))
            except Exception as e:
                logger.error(f"Erro ao buscar empresa no MongoDB: {e}")
    
    # Formatar CPF
    cpf_formatado = formatar_cpf(calc_auto100.cpf) if calc_auto100.cpf else 'N/A'
    
    # Buscar nome do trabalhador
    nome_trabalhador = 'N/A'
    try:
        db_mongo = get_sync_db()
        s2500_collection = db_mongo['s2500_drafts']
        draft = s2500_collection.find_one({'nrProcTrab': processo.nrProcTrab})
        
        if draft and 'formData' in draft:
            form_data = draft['formData']
            if 'ideTrab' in form_data:
                ide_trab = form_data['ideTrab']
                # Suporta dict ou list
                if isinstance(ide_trab, dict):
                    nome_trabalhador = ide_trab.get('nmTrab', 'N/A')
                elif isinstance(ide_trab, list) and len(ide_trab) > 0:
                    nome_trabalhador = ide_trab[0].get('nmTrab', 'N/A')
    except Exception as e:
        logger.error(f"Erro ao buscar trabalhador no MongoDB: {e}")
    
    # Buscar detalhes ordenados CRONOLOGICAMENTE
    from sqlalchemy import func
    detalhes = db.query(CalcAuto100CorrecDetalhe).filter(
        CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_auto100.id
    ).order_by(
        # Ordenação cronológica: converter MM/YYYY para YYYY-MM
        func.substr(CalcAuto100CorrecDetalhe.perRef, 4, 4) + '-' + func.substr(CalcAuto100CorrecDetalhe.perRef, 1, 2)
    ).all()
    
    # Criar CSV em memória
    output = StringIO()
    writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_MINIMAL)
    
    # Cabeçalho do arquivo
    writer.writerow(['RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA'])
    writer.writerow([''])
    writer.writerow(['Processo:', processo.nrProcTrab])
    writer.writerow(['CNPJ:', cnpj])
    writer.writerow(['Razão Social:', razao_social])
    writer.writerow(['CPF:', cpf_formatado])
    writer.writerow(['Nome:', nome_trabalhador])
    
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
    
    # Dados dos detalhes
    for det in detalhes:
        # Calcular Total = Original + Juros
        total_sem_multa = (det.vrCR_original or 0) + (det.valor_juros or 0)
        # Calcular Total Geral = Total + Multa
        total_geral = total_sem_multa + (det.valor_multa or 0)
        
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
    
    # Linha em branco
    writer.writerow([''])
    
    # Totalizadores
    writer.writerow(['TOTALIZADORES'])
    writer.writerow(['Total de Tributos:', len(detalhes)])
    writer.writerow(['Total Principal (R$):', f"{calc_auto100.total_principal:.2f}".replace('.', ',')])
    writer.writerow(['Total Juros SELIC (R$):', f"{calc_auto100.total_juros:.2f}".replace('.', ',')])
    writer.writerow(['Total Multa (R$):', f"{calc_auto100.total_multa:.2f}".replace('.', ',')])
    writer.writerow(['TOTAL ATUALIZADO (R$):', f"{calc_auto100.total_atualizado:.2f}".replace('.', ',')])
    
    # Se houver parcelamento, adicionar seção
    parcelas = db.query(CalcAutoParcCorrec).filter(
        CalcAutoParcCorrec.evt_cont_proc_id == evt_cont_proc_id
    ).order_by(CalcAutoParcCorrec.parcela).all()
    
    if parcelas:
        writer.writerow([''])
        writer.writerow(['PARCELAMENTO'])
        writer.writerow(['Parcela', 'Vencimento', 'Valor Original (R$)', 'Juros (R$)', 'Total (R$)', 'Multa (R$)', 'Total Geral (R$)'])
        
        for parc in parcelas:
            # Calcular Total = Original + Juros
            total_sem_multa = parc.total_principal + parc.total_juros
            # Calcular Total Geral = Total + Multa
            total_geral = total_sem_multa + parc.total_multa
            
            writer.writerow([
                parc.parcela,
                parc.mesano_pagto.strftime('%m/%Y') if parc.mesano_pagto else '',
                f"{parc.total_principal:.2f}".replace('.', ','),
                f"{parc.total_juros:.2f}".replace('.', ','),
                f"{total_sem_multa:.2f}".replace('.', ','),
                f"{parc.total_multa:.2f}".replace('.', ','),
                f"{total_geral:.2f}".replace('.', ',')
            ])
    
    return output.getvalue()
