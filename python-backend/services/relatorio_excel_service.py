"""
Service para geração de relatórios em formato Excel

Exporta dados de correção monetária em Excel com formatação profissional
"""

import json as _json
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


def gerar_relatorio_excel(db: Session, evt_cont_proc_id: int) -> bytes:
    """
    Gera relatório Excel de correção monetária
    
    Args:
        db: Sessão do banco de dados
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Bytes do arquivo Excel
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
    
    # Buscar nome do trabalhador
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
    
    # Buscar detalhes ordenados CRONOLOGICAMENTE
    from sqlalchemy import func
    detalhes = db.query(CalcAuto100CorrecDetalhe).filter(
        CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_auto100.id
    ).order_by(
        # Ordenação cronológica: converter MM/YYYY para YYYY-MM
        func.substr(CalcAuto100CorrecDetalhe.perRef, 4, 4) + '-' + func.substr(CalcAuto100CorrecDetalhe.perRef, 1, 2)
    ).all()
    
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
    
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Título
    ws.merge_cells('A1:I1')
    cell = ws['A1']
    cell.value = 'RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA'
    cell.font = titulo_font
    cell.fill = titulo_fill
    cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 25
    
    # Informações do processo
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
    
    info_labels = [
        ('Processo:', processo.nrProcTrab),
        ('CNPJ:', cnpj),
        ('Razão Social:', razao_social),
        ('CPF:', cpf_formatado),
        ('Nome:', nome_trabalhador),
        ('Período Apuração/Pagamento:', per_apuracao),
        ('Data do Cálculo:', data_calculo)
    ]
    
    for label, value in info_labels:
        ws[f'A{row}'] = label
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = value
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
    
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = border
    
    row += 1
    
    # Dados
    for det in detalhes:
        # Calcular Total = Original + Juros
        total_sem_multa = (det.vrCR_original or 0) + (det.valor_juros or 0)
        # Calcular Total Geral = Total + Multa
        total_geral = total_sem_multa + (det.valor_multa or 0)
        
        ws.cell(row=row, column=1, value=det.perRef or '')
        ws.cell(row=row, column=2, value=det.tipo_contribuicao or '')
        ws.cell(row=row, column=3, value=det.codigo_receita or '')
        ws.cell(row=row, column=4, value=float(det.vrCR_original) if det.vrCR_original else 0)
        ws.cell(row=row, column=5, value=float(det.percentual_selic) if det.percentual_selic else 0)
        ws.cell(row=row, column=6, value=det.dias_atraso or 0)
        ws.cell(row=row, column=7, value=float(det.valor_juros) if det.valor_juros else 0)
        ws.cell(row=row, column=8, value=float(total_sem_multa))
        ws.cell(row=row, column=9, value=float(det.valor_multa) if det.valor_multa else 0)
        ws.cell(row=row, column=10, value=float(total_geral))
        
        # Formatação de moeda
        for col in [4, 7, 8, 9, 10]:
            ws.cell(row=row, column=col).number_format = 'R$ #,##0.00'
        
        # Formatação de percentual
        ws.cell(row=row, column=5).number_format = '0.00"%"'
        
        # Bordas
        for col in range(1, 10):
            ws.cell(row=row, column=col).border = border
        
        row += 1
    
    # Linha de totalizadores
    row += 1
    ws.merge_cells(f'A{row}:C{row}')
    cell = ws[f'A{row}']
    cell.value = 'TOTALIZADORES'
    cell.font = total_font
    cell.fill = total_fill
    cell.alignment = Alignment(horizontal='center')
    
    row += 1
    ws[f'A{row}'] = 'Total de Tributos:'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = len(detalhes)
    
    row += 1
    ws[f'A{row}'] = 'Total Principal:'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = float(calc_auto100.total_principal)
    ws[f'B{row}'].number_format = 'R$ #,##0.00'
    
    row += 1
    ws[f'A{row}'] = 'Total Juros SELIC:'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = float(calc_auto100.total_juros)
    ws[f'B{row}'].number_format = 'R$ #,##0.00'
    
    row += 1
    ws[f'A{row}'] = 'Total Multa:'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = float(calc_auto100.total_multa)
    ws[f'B{row}'].number_format = 'R$ #,##0.00'
    
    row += 1
    ws[f'A{row}'] = 'TOTAL ATUALIZADO:'
    ws[f'A{row}'].font = Font(size=12, bold=True)
    ws[f'B{row}'] = float(calc_auto100.total_atualizado)
    ws[f'B{row}'].number_format = 'R$ #,##0.00'
    ws[f'B{row}'].font = Font(size=12, bold=True)
    ws[f'B{row}'].fill = PatternFill(start_color='FFD966', end_color='FFD966', fill_type='solid')
    
    # Ajustar largura das colunas
    column_widths = [15, 30, 10, 15, 10, 8, 15, 15, 18]
    for i, width in enumerate(column_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    
    # Se houver parcelamento, criar nova aba
    parcelas = db.query(CalcAutoParcCorrec).filter(
        CalcAutoParcCorrec.evt_cont_proc_id == evt_cont_proc_id
    ).order_by(CalcAutoParcCorrec.parcela).all()
    
    if parcelas:
        ws_parc = wb.create_sheet("Parcelamento")
        
        # Título
        ws_parc.merge_cells('A1:F1')
        cell = ws_parc['A1']
        cell.value = 'PARCELAMENTO'
        cell.font = titulo_font
        cell.fill = titulo_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        ws_parc.row_dimensions[1].height = 25
        
        # Cabeçalho
        parc_headers = ['Parcela', 'Vencimento', 'Valor Original', 'Juros', 'Multa', 'Valor Atualizado']
        for col, header in enumerate(parc_headers, start=1):
            cell = ws_parc.cell(row=3, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = border
        
        # Dados
        row = 4
        for parc in parcelas:
            ws_parc.cell(row=row, column=1, value=parc.parcela)
            ws_parc.cell(row=row, column=2, value=parc.mesano_pagto.strftime('%m/%Y') if parc.mesano_pagto else '')
            ws_parc.cell(row=row, column=3, value=float(parc.total_principal))
            ws_parc.cell(row=row, column=4, value=float(parc.total_juros))
            ws_parc.cell(row=row, column=5, value=float(parc.total_multa))
            ws_parc.cell(row=row, column=6, value=float(parc.total_atualizado))
            
            # Formatação
            for col in [3, 4, 5, 6]:
                ws_parc.cell(row=row, column=col).number_format = 'R$ #,##0.00'
                ws_parc.cell(row=row, column=col).border = border
            
            ws_parc.cell(row=row, column=1).border = border
            ws_parc.cell(row=row, column=2).border = border
            
            row += 1
        
        # Ajustar larguras
        ws_parc.column_dimensions['A'].width = 10
        ws_parc.column_dimensions['B'].width = 15
        ws_parc.column_dimensions['C'].width = 18
        ws_parc.column_dimensions['D'].width = 18
        ws_parc.column_dimensions['E'].width = 18
        ws_parc.column_dimensions['F'].width = 20
    
    # Salvar em bytes
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output.getvalue()
