"""
Service para geração de relatórios em formato PDF

Exporta dados de correção monetária em PDF formatado profissionalmente
"""

import logging
from sqlalchemy.orm import Session, joinedload
import json as _json
from models import (
    EvtContProc, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, IdeTrab,
    S2500Draft
)
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from decimal import Decimal
from datetime import datetime, timedelta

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


def calcular_vencimento(competencia: str) -> str:
    """
    Calcula vencimento: dia 20 do mês seguinte à competência.
    Se dia 20 cair em fim de semana, antecipar para sexta-feira.
    
    Args:
        competencia: String no formato MM/YYYY
    
    Returns:
        String formatada DD/MM/YYYY
    """
    if not competencia or '/' not in competencia:
        return 'N/A'
    
    try:
        mes, ano = competencia.split('/')
        mes_int = int(mes)
        ano_int = int(ano)
        
        # Calcular mês seguinte
        mes_venc = mes_int + 1
        ano_venc = ano_int
        if mes_venc > 12:
            mes_venc = 1
            ano_venc += 1
        
        # Data do vencimento: dia 20
        data_venc = datetime(ano_venc, mes_venc, 20)
        
        # Se cair em sábado (5) ou domingo (6), antecipar
        if data_venc.weekday() == 5:  # Sábado
            data_venc = data_venc - timedelta(days=1)
        elif data_venc.weekday() == 6:  # Domingo
            data_venc = data_venc - timedelta(days=2)
        
        return data_venc.strftime('%d/%m/%Y')
    except:
        return 'N/A'


def gerar_relatorio_pdf(db: Session, evt_cont_proc_id: int) -> bytes:
    """
    Gera relatório PDF de correção monetária
    
    Args:
        db: Sessão do banco de dados
        evt_cont_proc_id: ID do processo (EvtContProc)
    
    Returns:
        Bytes do arquivo PDF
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
    
    # Tentar obter razão social de múltiplas fontes
    razao_social = 'N/A'
    cnpj = 'N/A'
    if empresa:
        logger.info(f"Empresa encontrada: ID={getattr(empresa, 'id', None)}, CNPJ={getattr(empresa, 'nrinsc', None)}")
        logger.info(f"Razão Social={getattr(empresa, 'razao_social', None)}, Nome={getattr(empresa, 'nome', None)}, Fantasia={getattr(empresa, 'nome_fantasia', None)}")
        cnpj = formatar_cnpj(getattr(empresa, 'nrinsc', None)) if getattr(empresa, 'nrinsc', None) else 'N/A'
        # Tentar pegar razão social do SQLite
        for campo in ['razao_social', 'nome_fantasia', 'nome']:
            valor = getattr(empresa, campo, None)
            if valor:
                razao_social = valor
                break
        # Se nao tem no SQLite, tentar buscar no S2500Draft
        if razao_social == 'N/A':
            logger.info("Tentando buscar razao social no S2500Draft...")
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
                else:
                    logger.warning(f"Draft nao encontrado para processo {processo.nrProcTrab}")
            except Exception as e:
                logger.error(f"Erro ao buscar empresa no S2500Draft: {e}", exc_info=True)
    else:
        logger.warning("Empresa não encontrada no relacionamento do processo")
    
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
    
    # Buscar detalhes ordenados CRONOLOGICAMENTE
    from sqlalchemy import func
    detalhes = db.query(CalcAuto100CorrecDetalhe).filter(
        CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_auto100.id
    ).order_by(
        # Ordenação cronológica: converter MM/YYYY para YYYY-MM
        func.substr(CalcAuto100CorrecDetalhe.perRef, 4, 4) + '-' + func.substr(CalcAuto100CorrecDetalhe.perRef, 1, 2),
        CalcAuto100CorrecDetalhe.codigo_receita
    ).all()
    
    # Calcular período do processo (primeira e última competência)
    periodo_processo = 'N/A'
    if detalhes:
        primeira_comp = detalhes[0].perRef
        ultima_comp = detalhes[-1].perRef
        if primeira_comp and ultima_comp:
            periodo_processo = f"{primeira_comp} a {ultima_comp}"
    
    # Criar PDF em memória
    buffer = BytesIO()
    
    # Função para adicionar numeração de páginas
    def add_page_number(canvas, doc):
        """Adiciona número da página no rodapé (compacto)"""
        page_num = canvas.getPageNumber()
        text = f"Página {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.drawCentredString(landscape(A4)[0] / 2, 0.5*cm, text)
        canvas.restoreState()
    
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=0.7*cm,  # cabeçalho reduzido
        bottomMargin=0.7*cm  # rodapé reduzido
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    titulo_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    info_style = ParagraphStyle(
        'InfoStyle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6
    )
    
    # Elementos do documento
    elements = []
    
    # Título
    elements.append(Paragraph('RELATÓRIO DE CORREÇÃO MONETÁRIA', titulo_style))
    elements.append(Spacer(1, 0.2*cm))
    
    # Informações da empresa e processo
    # Formatar perApurPgto para calcular vencimento
    per_apuracao = 'N/A'
    if processo.perApurPgto:
        if hasattr(processo.perApurPgto, 'strftime'):
            per_apuracao = processo.perApurPgto.strftime('%m/%Y')
        else:
            per_apuracao = str(processo.perApurPgto)
    
    # Calcular vencimento (dia 20 do mês seguinte)
    vencimento = calcular_vencimento(per_apuracao)
    
    # Formatar calculado_em
    data_calculo = 'N/A'
    if calc_auto100.calculado_em:
        if hasattr(calc_auto100.calculado_em, 'strftime'):
            data_calculo = calc_auto100.calculado_em.strftime('%d/%m/%Y %H:%M')
        else:
            data_calculo = str(calc_auto100.calculado_em)
    
    info_data = [
        ['Empresa:', razao_social, 'CNPJ:', cnpj],
        ['Processo:', processo.nrProcTrab, 'CPF Trabalhador:', cpf_formatado],
        ['Nome Trabalhador:', nome_trabalhador, 'Período Processo:', periodo_processo],
        ['Vencimento:', vencimento, 'Data Cálculo:', data_calculo]
    ]
    
    info_table = Table(info_data, colWidths=[3*cm, 6*cm, 3*cm, 6*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E7E6E6')),
        ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#E7E6E6')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*cm))
    
    # Tabela de detalhes - garantir subtotais na última linha de cada página (blocos de 25)
    LINHAS_POR_PAGINA = 25
    table_data = [[
        'Comp.',
        'Tipo Contribuição',
        'Cód.',
        'Original',
        'SELIC\n%',
        'Dias',
        'Juros',
        'Total',
        'Multa',
        'Total Geral'
    ]]
    # Totais gerais
    total_geral_original = 0
    total_geral_juros = 0
    total_geral_total = 0
    total_geral_multa = 0
    total_geral_final = 0
    # Subtotais removidos
    # Processar em blocos de 25 linhas
    detalhes_blocos = [detalhes[i:i+LINHAS_POR_PAGINA] for i in range(0, len(detalhes), LINHAS_POR_PAGINA)]
    linha_atual = 1  # Começa após o cabeçalho
    for bloco in detalhes_blocos:
        if not bloco:
            continue  # Não processa blocos vazios
        for det in bloco:
            total_sem_multa = (det.vrCR_original or 0) + (det.valor_juros or 0)
            total_geral = total_sem_multa + (det.valor_multa or 0)
            total_geral_original += det.vrCR_original or 0
            total_geral_juros += det.valor_juros or 0
            total_geral_total += total_sem_multa
            total_geral_multa += det.valor_multa or 0
            total_geral_final += total_geral
            table_data.append([
                det.perRef or '',
                (det.tipo_contribuicao or '')[:20],
                det.codigo_receita or '',
                f"R$ {det.vrCR_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.vrCR_original else 'R$ 0,00',
                f"{det.percentual_selic:.2f}%".replace('.', ',') if det.percentual_selic else '0,00%',
                str(det.dias_atraso or 0),
                f"R$ {det.valor_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.valor_juros else 'R$ 0,00',
                f"R$ {total_sem_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {det.valor_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.valor_multa else 'R$ 0,00',
                f"R$ {total_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            ])
            linha_atual += 1

    # Adicionar TOTAL GERAL ao final, apenas uma vez
    if total_geral_original > 0 or total_geral_juros > 0 or total_geral_total > 0 or total_geral_multa > 0 or total_geral_final > 0:
        table_data.append([
            '', 'TOTAL GERAL:', '',
            f"R$ {total_geral_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            '', '',
            f"R$ {total_geral_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {total_geral_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {total_geral_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {total_geral_final:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        ])
    total_geral_row = len(table_data) - 1
    
    detalhe_table = Table(table_data, colWidths=[1.2*cm, 4*cm, 1.2*cm, 2*cm, 1.2*cm, 0.8*cm, 2*cm, 2.2*cm, 2*cm, 2.5*cm], repeatRows=1)
    
    # Estilo base
    style_list = [
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5B9BD5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        
        # Dados
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 7),
        ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Competência
        ('ALIGN', (2, 1), (2, -1), 'CENTER'),  # Código
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),  # Valores
        ('ALIGN', (5, 1), (5, -1), 'CENTER'),  # Dias
        
        # Bordas
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
        
        # Zebrado (apenas linhas normais de dados)
        *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F2F2F2')) 
            for i in range(2, len(table_data)-1, 2) 
            if i != total_geral_row]
    ]
    
    # Subtotais removidos
    
    # Adicionar estilo para linha de TOTAL GERAL
    style_list.extend([
        ('BACKGROUND', (0, total_geral_row), (-1, total_geral_row), colors.HexColor('#FFD966')),
        ('FONTNAME', (0, total_geral_row), (-1, total_geral_row), 'Helvetica-Bold'),
        ('FONTSIZE', (0, total_geral_row), (-1, total_geral_row), 9),
        ('TEXTCOLOR', (0, total_geral_row), (-1, total_geral_row), colors.black)
    ])
    
    detalhe_table.setStyle(TableStyle(style_list))
    
    elements.append(detalhe_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Resumo Previdenciário
    # Calcular total sem multa (Principal + Juros)
    total_sem_multa = calc_auto100.total_principal + calc_auto100.total_juros
    
    total_data = [
        ['RESUMO PREVIDENCIÁRIO', ''],
        ['Total de Tributos:', str(len(detalhes))],
        ['Total Principal:', f"R$ {calc_auto100.total_principal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Total Juros SELIC:', f"R$ {calc_auto100.total_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Total (Principal + Juros):', f"R$ {total_sem_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Total Multa:', f"R$ {calc_auto100.total_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['TOTAL GERAL:', f"R$ {calc_auto100.total_atualizado:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')]
    ]
    
    total_table = Table(total_data, colWidths=[6*cm, 6*cm])
    total_table.setStyle(TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('SPAN', (0, 0), (-1, 0)),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        
        # Linhas
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        
        # Total final destacado
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFD966')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
    ]))
    
    elements.append(total_table)
    
    # Se houver parcelamento, adicionar
    parcelas = db.query(CalcAutoParcCorrec).filter(
        CalcAutoParcCorrec.evt_cont_proc_id == evt_cont_proc_id
    ).order_by(CalcAutoParcCorrec.parcela).all()
    
    if parcelas:
        elements.append(Spacer(1, 0.7*cm))
        elements.append(Paragraph('PARCELAMENTO', titulo_style))
        elements.append(Spacer(1, 0.3*cm))
        
        parc_data = [['Parcela', 'Vencimento', 'Original', 'Juros', 'Total', 'Multa', 'Total Geral']]
        
        # Variáveis para subtotais de parcelamento
        PARC_LINHAS_POR_PAGINA = 20
        parc_contador = 0
        parc_subtotal_original = 0
        parc_subtotal_juros = 0
        parc_subtotal_total = 0
        parc_subtotal_multa = 0
        parc_subtotal_geral = 0
        
        # Totais gerais do parcelamento
        parc_total_original = 0
        parc_total_juros = 0
        parc_total_total = 0
        parc_total_multa = 0
        parc_total_geral = 0
        
        for idx, parc in enumerate(parcelas, 1):
            # Calcular Total = Original + Juros
            total_sem_multa = parc.total_principal + parc.total_juros
            # Calcular Total Geral = Total + Multa
            total_geral = total_sem_multa + parc.total_multa
            
            # Acumular subtotais
            parc_subtotal_original += parc.total_principal
            parc_subtotal_juros += parc.total_juros
            parc_subtotal_total += total_sem_multa
            parc_subtotal_multa += parc.total_multa
            parc_subtotal_geral += total_geral
            
            # Acumular totais gerais
            parc_total_original += parc.total_principal
            parc_total_juros += parc.total_juros
            parc_total_total += total_sem_multa
            parc_total_multa += parc.total_multa
            parc_total_geral += total_geral
            
            parc_data.append([
                str(parc.parcela),
                parc.mesano_pagto.strftime('%m/%Y') if parc.mesano_pagto else '',
                f"R$ {parc.total_principal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {parc.total_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {total_sem_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {parc.total_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"R$ {total_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            ])
            
            parc_contador += 1
            
            # Adicionar subtotal a cada PARC_LINHAS_POR_PAGINA linhas
            if parc_contador == PARC_LINHAS_POR_PAGINA and idx < len(parcelas):
                parc_data.append([
                    '', 'SUBTOTAL:',
                    f"R$ {parc_subtotal_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {parc_subtotal_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {parc_subtotal_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {parc_subtotal_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    f"R$ {parc_subtotal_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                ])
                # Resetar contadores
                parc_contador = 0
                parc_subtotal_original = 0
                parc_subtotal_juros = 0
                parc_subtotal_total = 0
                parc_subtotal_multa = 0
                parc_subtotal_geral = 0
        
        # Adicionar TOTAL GERAL ao final
        parc_data.append([
            '', 'TOTAL GERAL:',
            f"R$ {parc_total_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {parc_total_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {parc_total_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {parc_total_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {parc_total_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        ])
        
        # Identificar linhas de subtotal e total geral no parcelamento
        parc_subtotal_rows = []
        parc_total_geral_row = len(parc_data) - 1
        
        for i, row in enumerate(parc_data):
            if len(row) > 1 and isinstance(row[1], str) and 'SUBTOTAL:' in row[1]:
                parc_subtotal_rows.append(i)
        
        parc_table = Table(parc_data, colWidths=[1.5*cm, 2.5*cm, 2.8*cm, 2.8*cm, 2.8*cm, 2.8*cm, 3*cm], repeatRows=1)
        
        parc_style_list = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5B9BD5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
            
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
            
            # Zebrado (apenas linhas normais)
            *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F2F2F2')) 
              for i in range(2, len(parc_data)-1, 2) 
              if i not in parc_subtotal_rows and i != parc_total_geral_row]
        ]
        
        # Adicionar estilo para linhas de SUBTOTAL do parcelamento
        for row_idx in parc_subtotal_rows:
            parc_style_list.extend([
                ('BACKGROUND', (0, row_idx), (-1, row_idx), colors.HexColor('#D9E1F2')),
                ('FONTNAME', (0, row_idx), (-1, row_idx), 'Helvetica-Bold'),
                ('FONTSIZE', (0, row_idx), (-1, row_idx), 8),
                ('TEXTCOLOR', (0, row_idx), (-1, row_idx), colors.HexColor('#1F4E78'))
            ])
        
        # Adicionar estilo para linha de TOTAL GERAL do parcelamento
        parc_style_list.extend([
            ('BACKGROUND', (0, parc_total_geral_row), (-1, parc_total_geral_row), colors.HexColor('#FFD966')),
            ('FONTNAME', (0, parc_total_geral_row), (-1, parc_total_geral_row), 'Helvetica-Bold'),
            ('FONTSIZE', (0, parc_total_geral_row), (-1, parc_total_geral_row), 9),
            ('TEXTCOLOR', (0, parc_total_geral_row), (-1, parc_total_geral_row), colors.black)
        ])
        
        parc_table.setStyle(TableStyle(parc_style_list))
        
        elements.append(parc_table)
        elements.append(Spacer(1, 0.5*cm))
        
        # Totalizador do Parcelamento
        # Calcular totais
        total_parc_principal = sum(p.total_principal for p in parcelas)
        total_parc_juros = sum(p.total_juros for p in parcelas)
        total_parc_sem_multa = total_parc_principal + total_parc_juros
        total_parc_multa = sum(p.total_multa for p in parcelas)
        total_parc_geral = sum(p.total_atualizado for p in parcelas)
        
        parc_total_data = [
            ['RESUMO PREVIDENCIÁRIO - PARCELAMENTO', ''],
            ['Total de Parcelas:', str(len(parcelas))],
            ['Total Principal:', f"R$ {total_parc_principal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
            ['Total Juros SELIC:', f"R$ {total_parc_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
            ['Total (Principal + Juros):', f"R$ {total_parc_sem_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
            ['Total Multa:', f"R$ {total_parc_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
            ['TOTAL GERAL:', f"R$ {total_parc_geral:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')]
        ]
        
        parc_total_table = Table(parc_total_data, colWidths=[6*cm, 6*cm])
        parc_total_table.setStyle(TableStyle([
            # Cabeçalho
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('SPAN', (0, 0), (-1, 0)),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            # Linhas
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            
            # Total final destacado
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFD966')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
        ]))
        
        elements.append(parc_total_table)
    
    # Gerar PDF com numeração de páginas
    doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)
    buffer.seek(0)
    
    return buffer.getvalue()
