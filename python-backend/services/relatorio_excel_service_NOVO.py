"""
Service para geração de relatórios em formato Excel

Exporta dados de correção monetária em Excel com formatação profissional
"""

import json as _json
import logging
from sqlalchemy.orm import Session, joinedload
from models import (
    EvtContProc, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, IdeTrab,
    S2500Draft
)
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO
from decimal import Decimal
from datetime import datetime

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


def gerar_relatorio_excel(db: Session, evt_cont_proc_id: int) -> bytes:
    """
    Gera relatório Excel de correção monetária
    
    Args:
        db: Sessão do banco de dados
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Bytes do arquivo Excel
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
            # Se nao tem no SQLite, tentar buscar no S2500Draft
            try:
                draft = db.query(S2500Draft).filter(S2500Draft.nr_proc_trab == processo.nrProcTrab).first()
                if draft and draft.form_data:
                    form_data = _json.loads(draft.form_data)
                    ide_emp = form_data.get('ideEmpregador')
                    if isinstance(ide_emp, list) and len(ide_emp) > 0:
                        ide_emp = ide_emp[0]
                    if ide_emp and isinstance(ide_emp, dict):
                        for campo in ['nmRazao', 'nmEmpresa', 'nome', 'razao_social', 'nome_fantasia']:
                            valor = ide_emp.get(campo)
                            if valor:
                                razao_social = valor
                                logger.info(f"Razao social do S2500Draft: {razao_social}")
                                break
            except Exception as e:
                logger.error(f"Erro ao buscar empresa no S2500Draft: {e}")
    
    # Formatar CPF
    cpf_formatado = formatar_cpf(calc_auto100.cpf) if calc_auto100.cpf else 'N/A'
    
    # Buscar nome do trabalhador do S2500Draft
    nome_trabalhador = 'N/A'
    try:
        draft = db.query(S2500Draft).filter(S2500Draft.nr_proc_trab == processo.nrProcTrab).first()
        if draft:
            # Try direct column first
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
    
    # Criar workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Resumo"
    
    # Estilos
    titulo_font = Font(name='Arial', size=14, bold=True, color='FFFFFF')
    titulo_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='5B9BD5', end_color='5B9BD5', fill_type='solid')
    header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    
    total_font = Font(name='Arial', size=11, bold=True)
    total_fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
    total_geral_fill = PatternFill(start_color='FFD966', end_color='FFD966', fill_type='solid')
    
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Título
    ws.merge_cells('A1:J1')
    cell = ws['A1']
    cell.value = 'RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA'
    cell.font = titulo_font
    cell.fill = titulo_fill
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = border
    ws.row_dimensions[1].height = 25
    
    # Informações do cabeçalho
    row = 3
    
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
    
    # Informações em formato de tabela
    info_data = [
        ['Empresa:', razao_social, 'CNPJ:', cnpj],
        ['Processo:', processo.nrProcTrab, 'CPF Trabalhador:', cpf_formatado],
        ['Nome Trabalhador:', nome_trabalhador, 'Período Processo:', periodo_processo],
        ['Período Apuração/Pgto:', per_apuracao, 'Data Cálculo:', data_calculo]
    ]
    
    for info_row in info_data:
        ws[f'A{row}'] = info_row[0]
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'A{row}'].border = border
        ws[f'A{row}'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
        
        ws.merge_cells(f'B{row}:E{row}')
        ws[f'B{row}'] = info_row[1]
        ws[f'B{row}'].border = border
        
        ws[f'F{row}'] = info_row[2]
        ws[f'F{row}'].font = Font(bold=True)
        ws[f'F{row}'].border = border
        ws[f'F{row}'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
        
        ws.merge_cells(f'G{row}:J{row}')
        ws[f'G{row}'] = info_row[3]
        ws[f'G{row}'].border = border
        
        row += 1
    
    # Espaço
    row += 1
    
    # Cabeçalho da tabela
    headers = [
        'Competência',
        'Tipo Contribuição',
        'Código',
        'Valor Original',
        'SELIC %',
        'Dias',
        'Juros SELIC',
        'Total',
        'Multa',
        'Total Geral'
    ]
    
    header_row = row
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = border
    
    row += 1
    
    # Totalizadores para somar colunas
    total_original = 0
    total_juros = 0
    total_soma = 0
    total_multa = 0
    total_geral = 0
    
    # Dados
    for det in detalhes:
        # Calcular Total = Original + Juros
        total_sem_multa = (det.vrCR_original or 0) + (det.valor_juros or 0)
        # Calcular Total Geral = Total + Multa
        total_g = total_sem_multa + (det.valor_multa or 0)
        
        # Acumular totais
        total_original += det.vrCR_original or 0
        total_juros += det.valor_juros or 0
        total_soma += total_sem_multa
        total_multa += det.valor_multa or 0
        total_geral += total_g
        
        ws.cell(row=row, column=1, value=det.perRef or '')
        ws.cell(row=row, column=2, value=det.tipo_contribuicao or '')
        ws.cell(row=row, column=3, value=det.codigo_receita or '')
        ws.cell(row=row, column=4, value=float(det.vrCR_original) if det.vrCR_original else 0)
        ws.cell(row=row, column=5, value=float(det.percentual_selic) if det.percentual_selic else 0)
        ws.cell(row=row, column=6, value=det.dias_atraso or 0)
        ws.cell(row=row, column=7, value=float(det.valor_juros) if det.valor_juros else 0)
        ws.cell(row=row, column=8, value=float(total_sem_multa))
        ws.cell(row=row, column=9, value=float(det.valor_multa) if det.valor_multa else 0)
        ws.cell(row=row, column=10, value=float(total_g))
        
        # Formatação de moeda
        for col in [4, 7, 8, 9, 10]:
            ws.cell(row=row, column=col).number_format = 'R$ #,##0.00'
            ws.cell(row=row, column=col).border = border
        
        # Formatação de percentual
        ws.cell(row=row, column=5).number_format = '0.00"%"'
        
        # Bordas
        for col in range(1, 11):
            ws.cell(row=row, column=col).border = border
        
        row += 1
    
    # Linha de TOTAIS DAS COLUNAS
    ws.cell(row=row, column=1, value='')
    ws.cell(row=row, column=2, value='TOTAL GERAL:')
    ws.cell(row=row, column=2).font = Font(bold=True, size=11)
    ws.cell(row=row, column=2).fill = total_geral_fill
    ws.cell(row=row, column=3, value='')
    
    ws.cell(row=row, column=4, value=float(total_original))
    ws.cell(row=row, column=4).number_format = 'R$ #,##0.00'
    ws.cell(row=row, column=4).font = Font(bold=True)
    ws.cell(row=row, column=4).fill = total_geral_fill
    
    ws.cell(row=row, column=5, value='')
    ws.cell(row=row, column=6, value='')
    
    ws.cell(row=row, column=7, value=float(total_juros))
    ws.cell(row=row, column=7).number_format = 'R$ #,##0.00'
    ws.cell(row=row, column=7).font = Font(bold=True)
    ws.cell(row=row, column=7).fill = total_geral_fill
    
    ws.cell(row=row, column=8, value=float(total_soma))
    ws.cell(row=row, column=8).number_format = 'R$ #,##0.00'
    ws.cell(row=row, column=8).font = Font(bold=True)
    ws.cell(row=row, column=8).fill = total_geral_fill
    
    ws.cell(row=row, column=9, value=float(total_multa))
    ws.cell(row=row, column=9).number_format = 'R$ #,##0.00'
    ws.cell(row=row, column=9).font = Font(bold=True)
    ws.cell(row=row, column=9).fill = total_geral_fill
    
    ws.cell(row=row, column=10, value=float(total_geral))
    ws.cell(row=row, column=10).number_format = 'R$ #,##0.00'
    ws.cell(row=row, column=10).font = Font(bold=True, size=11)
    ws.cell(row=row, column=10).fill = total_geral_fill
    
    # Bordas na linha de total
    for col in range(1, 11):
        ws.cell(row=row, column=col).border = border
    
    # Espaço
    row += 2
    
    # Resumo Previdenciário
    ws.merge_cells(f'A{row}:B{row}')
    cell = ws[f'A{row}']
    cell.value = 'RESUMO PREVIDENCIÁRIO'
    cell.font = Font(size=12, bold=True, color='FFFFFF')
    cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    cell.alignment = Alignment(horizontal='center')
    cell.border = border
    
    row += 1
    
    resumo_data = [
        ('Total de Tributos:', len(detalhes)),
        ('Total Principal:', calc_auto100.total_principal),
        ('Total Juros SELIC:', calc_auto100.total_juros),
        ('Total (Principal + Juros):', calc_auto100.total_principal + calc_auto100.total_juros),
        ('Total Multa:', calc_auto100.total_multa),
        ('TOTAL GERAL:', calc_auto100.total_atualizado)
    ]
    
    for label, value in resumo_data:
        ws[f'A{row}'] = label
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'A{row}'].border = border
        
        if isinstance(value, (int, float, Decimal)):
            ws[f'B{row}'] = float(value)
            if label != 'Total de Tributos:':
                ws[f'B{row}'].number_format = 'R$ #,##0.00'
        else:
            ws[f'B{row}'] = value
        
        ws[f'B{row}'].border = border
        
        # Destacar TOTAL GERAL
        if 'TOTAL GERAL' in label:
            ws[f'A{row}'].font = Font(size=12, bold=True)
            ws[f'A{row}'].fill = total_geral_fill
            ws[f'B{row}'].font = Font(size=12, bold=True)
            ws[f'B{row}'].fill = total_geral_fill
        
        row += 1
    
    # Ajustar largura das colunas
    column_widths = [15, 30, 10, 15, 10, 8, 15, 15, 15, 18]
    for i, width in enumerate(column_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    
    # ========== ABA PARCELAMENTO ==========
    parcelas = db.query(CalcAutoParcCorrec).filter(
        CalcAutoParcCorrec.evt_cont_proc_id == evt_cont_proc_id
    ).order_by(CalcAutoParcCorrec.parcela).all()
    
    if parcelas:
        ws_parc = wb.create_sheet("Parcelamento")
        
        # Título
        ws_parc.merge_cells('A1:G1')
        cell = ws_parc['A1']
        cell.value = 'PARCELAMENTO'
        cell.font = titulo_font
        cell.fill = titulo_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
        ws_parc.row_dimensions[1].height = 25
        
        # Informações do cabeçalho (mesmas da aba Resumo)
        row_p = 3
        for info_row in info_data:
            ws_parc[f'A{row_p}'] = info_row[0]
            ws_parc[f'A{row_p}'].font = Font(bold=True)
            ws_parc[f'A{row_p}'].border = border
            ws_parc[f'A{row_p}'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
            
            ws_parc.merge_cells(f'B{row_p}:D{row_p}')
            ws_parc[f'B{row_p}'] = info_row[1]
            ws_parc[f'B{row_p}'].border = border
            
            ws_parc[f'E{row_p}'] = info_row[2]
            ws_parc[f'E{row_p}'].font = Font(bold=True)
            ws_parc[f'E{row_p}'].border = border
            ws_parc[f'E{row_p}'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
            
            ws_parc.merge_cells(f'F{row_p}:G{row_p}')
            ws_parc[f'F{row_p}'] = info_row[3]
            ws_parc[f'F{row_p}'].border = border
            
            row_p += 1
        
        # Espaço
        row_p += 1
        
        # Cabeçalho
        parc_headers = ['Parcela', 'Vencimento', 'Valor Original', 'Juros', 'Total', 'Multa', 'Total Geral']
        for col, header in enumerate(parc_headers, start=1):
            cell = ws_parc.cell(row=row_p, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = border
        
        row_p += 1
        
        # Totalizadores do parcelamento
        parc_total_original = 0
        parc_total_juros = 0
        parc_total_soma = 0
        parc_total_multa = 0
        parc_total_geral = 0
        
        # Dados
        for parc in parcelas:
            # Calcular Total = Original + Juros
            total_sem_multa_p = parc.total_principal + parc.total_juros
            # Calcular Total Geral = Total + Multa
            total_geral_p = total_sem_multa_p + parc.total_multa
            
            # Acumular totais
            parc_total_original += parc.total_principal
            parc_total_juros += parc.total_juros
            parc_total_soma += total_sem_multa_p
            parc_total_multa += parc.total_multa
            parc_total_geral += total_geral_p
            
            ws_parc.cell(row=row_p, column=1, value=parc.parcela)
            ws_parc.cell(row=row_p, column=2, value=parc.mesano_pagto.strftime('%m/%Y') if parc.mesano_pagto else '')
            ws_parc.cell(row=row_p, column=3, value=float(parc.total_principal))
            ws_parc.cell(row=row_p, column=4, value=float(parc.total_juros))
            ws_parc.cell(row=row_p, column=5, value=float(total_sem_multa_p))
            ws_parc.cell(row=row_p, column=6, value=float(parc.total_multa))
            ws_parc.cell(row=row_p, column=7, value=float(total_geral_p))
            
            # Formatação
            for col in [3, 4, 5, 6, 7]:
                ws_parc.cell(row=row_p, column=col).number_format = 'R$ #,##0.00'
                ws_parc.cell(row=row_p, column=col).border = border
            
            ws_parc.cell(row=row_p, column=1).border = border
            ws_parc.cell(row=row_p, column=2).border = border
            ws_parc.cell(row=row_p, column=1).alignment = Alignment(horizontal='center')
            ws_parc.cell(row=row_p, column=2).alignment = Alignment(horizontal='center')
            
            row_p += 1
        
        # Linha de TOTAIS DO PARCELAMENTO
        ws_parc.cell(row=row_p, column=1, value='')
        ws_parc.cell(row=row_p, column=2, value='TOTAL GERAL:')
        ws_parc.cell(row=row_p, column=2).font = Font(bold=True, size=11)
        ws_parc.cell(row=row_p, column=2).fill = total_geral_fill
        
        ws_parc.cell(row=row_p, column=3, value=float(parc_total_original))
        ws_parc.cell(row=row_p, column=3).number_format = 'R$ #,##0.00'
        ws_parc.cell(row=row_p, column=3).font = Font(bold=True)
        ws_parc.cell(row=row_p, column=3).fill = total_geral_fill
        
        ws_parc.cell(row=row_p, column=4, value=float(parc_total_juros))
        ws_parc.cell(row=row_p, column=4).number_format = 'R$ #,##0.00'
        ws_parc.cell(row=row_p, column=4).font = Font(bold=True)
        ws_parc.cell(row=row_p, column=4).fill = total_geral_fill
        
        ws_parc.cell(row=row_p, column=5, value=float(parc_total_soma))
        ws_parc.cell(row=row_p, column=5).number_format = 'R$ #,##0.00'
        ws_parc.cell(row=row_p, column=5).font = Font(bold=True)
        ws_parc.cell(row=row_p, column=5).fill = total_geral_fill
        
        ws_parc.cell(row=row_p, column=6, value=float(parc_total_multa))
        ws_parc.cell(row=row_p, column=6).number_format = 'R$ #,##0.00'
        ws_parc.cell(row=row_p, column=6).font = Font(bold=True)
        ws_parc.cell(row=row_p, column=6).fill = total_geral_fill
        
        ws_parc.cell(row=row_p, column=7, value=float(parc_total_geral))
        ws_parc.cell(row=row_p, column=7).number_format = 'R$ #,##0.00'
        ws_parc.cell(row=row_p, column=7).font = Font(bold=True, size=11)
        ws_parc.cell(row=row_p, column=7).fill = total_geral_fill
        
        # Bordas na linha de total
        for col in range(1, 8):
            ws_parc.cell(row=row_p, column=col).border = border
        
        # Espaço
        row_p += 2
        
        # Resumo do Parcelamento
        ws_parc.merge_cells(f'A{row_p}:B{row_p}')
        cell = ws_parc[f'A{row_p}']
        cell.value = 'RESUMO PREVIDENCIÁRIO - PARCELAMENTO'
        cell.font = Font(size=12, bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
        
        row_p += 1
        
        resumo_parc_data = [
            ('Total de Parcelas:', len(parcelas)),
            ('Total Principal:', parc_total_original),
            ('Total Juros SELIC:', parc_total_juros),
            ('Total (Principal + Juros):', parc_total_soma),
            ('Total Multa:', parc_total_multa),
            ('TOTAL GERAL:', parc_total_geral)
        ]
        
        for label, value in resumo_parc_data:
            ws_parc[f'A{row_p}'] = label
            ws_parc[f'A{row_p}'].font = Font(bold=True)
            ws_parc[f'A{row_p}'].border = border
            
            if isinstance(value, (int, float, Decimal)):
                ws_parc[f'B{row_p}'] = float(value)
                if label != 'Total de Parcelas:':
                    ws_parc[f'B{row_p}'].number_format = 'R$ #,##0.00'
            else:
                ws_parc[f'B{row_p}'] = value
            
            ws_parc[f'B{row_p}'].border = border
            
            # Destacar TOTAL GERAL
            if 'TOTAL GERAL' in label:
                ws_parc[f'A{row_p}'].font = Font(size=12, bold=True)
                ws_parc[f'A{row_p}'].fill = total_geral_fill
                ws_parc[f'B{row_p}'].font = Font(size=12, bold=True)
                ws_parc[f'B{row_p}'].fill = total_geral_fill
            
            row_p += 1
        
        # Ajustar larguras
        ws_parc.column_dimensions['A'].width = 10
        ws_parc.column_dimensions['B'].width = 15
        ws_parc.column_dimensions['C'].width = 18
        ws_parc.column_dimensions['D'].width = 18
        ws_parc.column_dimensions['E'].width = 18
        ws_parc.column_dimensions['F'].width = 18
        ws_parc.column_dimensions['G'].width = 20
    
    # Salvar em bytes
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output.getvalue()
