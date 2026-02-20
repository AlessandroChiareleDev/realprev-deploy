"""
Service para geração de relatórios no estilo DCTFWeb

Relatório com layout similar à DCTFWeb da Receita Federal
"""

import json as _json
import logging
from sqlalchemy.orm import Session, joinedload
from models import (
    EvtContProc, CalcAuto100Correc, CalcAuto100CorrecDetalhe,
    CalcAutoParcCorrec, CalcAutoParcCorrecDetalhe, IdeTrab,
    S2500Draft
)
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from io import BytesIO
from decimal import Decimal
from datetime import datetime
import os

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


def gerar_relatorio_dctfweb(db: Session, evt_cont_proc_id: int, logo_path: str = None) -> bytes:
    """
    Gera relatório PDF no estilo DCTFWeb
    
    Args:
        db: Sessão do banco de dados
        evt_cont_proc_id: ID do processo (EvtContProc)
        logo_path: Caminho para logo da empresa (opcional)
    
    Returns:
        Bytes do arquivo PDF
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
    
    # Criar PDF em memória
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                           topMargin=1.5*cm, bottomMargin=1.5*cm,
                           leftMargin=2*cm, rightMargin=2*cm)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Estilos customizados estilo DCTFWeb
    title_style = ParagraphStyle(
        'DCTFWebTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#003366'),
        alignment=TA_CENTER,
        spaceAfter=12,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'DCTFWebSubtitle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#003366'),
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )
    
    section_title_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.white,
        backColor=colors.HexColor('#003366'),
        alignment=TA_LEFT,
        spaceAfter=6,
        spaceBefore=12,
        fontName='Helvetica-Bold',
        leftIndent=6,
        rightIndent=6
    )
    
    # Logo (se fornecido)
    if logo_path and os.path.exists(logo_path):
        try:
            logo = Image(logo_path, width=4*cm, height=2*cm)
            logo.hAlign = 'LEFT'
            elements.append(logo)
            elements.append(Spacer(1, 0.3*cm))
        except Exception as e:
            logger.warning(f"Erro ao carregar logo: {e}")
    
    # Título principal estilo DCTFWeb
    elements.append(Paragraph('DECLARAÇÃO DE DÉBITOS E CRÉDITOS', title_style))
    elements.append(Paragraph('TRIBUTÁRIOS FEDERAIS PREVIDENCIÁRIOS', title_style))
    elements.append(Paragraph('E DE OUTRAS ENTIDADES E FUNDOS', title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações da Empresa (box estilo DCTFWeb)
    info_empresa_data = [
        ['IDENTIFICAÇÃO DO CONTRIBUINTE', ''],
        ['CNPJ:', cnpj],
        ['Razão Social:', razao_social],
        ['Processo Trabalhista:', processo.nrProcTrab],
    ]
    
    info_empresa_table = Table(info_empresa_data, colWidths=[5*cm, 12*cm])
    info_empresa_table.setStyle(TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
        ('SPAN', (0, 0), (-1, 0)),
        ('LEFTPADDING', (0, 0), (-1, 0), 6),
        
        # Labels
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#E8E8E8')),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        
        # Bordas
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#003366')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    
    elements.append(info_empresa_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Informações do Trabalhador
    info_trab_data = [
        ['IDENTIFICAÇÃO DO TRABALHADOR', ''],
        ['CPF:', cpf_formatado],
        ['Nome:', nome_trabalhador],
    ]
    
    info_trab_table = Table(info_trab_data, colWidths=[5*cm, 12*cm])
    info_trab_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('SPAN', (0, 0), (-1, 0)),
        ('LEFTPADDING', (0, 0), (-1, 0), 6),
        
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#E8E8E8')),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#003366')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    
    elements.append(info_trab_table)
    elements.append(Spacer(1, 0.7*cm))
    
    # Seção: DÉBITOS CONFESSADOS
    elements.append(Paragraph('DÉBITOS CONFESSADOS', section_title_style))
    elements.append(Spacer(1, 0.3*cm))
    
    # Tabela de débitos estilo DCTFWeb
    debitos_data = [[
        'Competência',
        'Cód.\nReceita',
        'Tipo\nContribuição',
        'Valor\nOriginal\n(R$)',
        'Juros/\nEncargos\n(R$)',
        'Multa\n(R$)',
        'Valor Total\nDevido\n(R$)'
    ]]
    
    # Totalizadores
    total_original = 0
    total_juros = 0
    total_multa = 0
    total_devido = 0
    
    for det in detalhes:
        valor_total = (det.vrCR_original or 0) + (det.valor_juros or 0) + (det.valor_multa or 0)
        
        total_original += det.vrCR_original or 0
        total_juros += det.valor_juros or 0
        total_multa += det.valor_multa or 0
        total_devido += valor_total
        
        debitos_data.append([
            det.perRef or '',
            det.codigo_receita or '',
            (det.tipo_contribuicao or '')[:15],
            f"R$ {det.vrCR_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.vrCR_original else 'R$ 0,00',
            f"R$ {det.valor_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.valor_juros else 'R$ 0,00',
            f"R$ {det.valor_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if det.valor_multa else 'R$ 0,00',
            f"R$ {valor_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        ])
    
    # Linha de totais
    debitos_data.append([
        '',
        '',
        'TOTAL:',
        f"R$ {total_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        f"R$ {total_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        f"R$ {total_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
        f"R$ {total_devido:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    ])
    
    debitos_table = Table(debitos_data, colWidths=[2*cm, 1.8*cm, 3.5*cm, 2.5*cm, 2.5*cm, 2*cm, 2.7*cm])
    debitos_table.setStyle(TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        
        # Dados
        ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -2), 8),
        ('ALIGN', (0, 1), (0, -2), 'CENTER'),  # Competência
        ('ALIGN', (1, 1), (1, -2), 'CENTER'),  # Código
        ('ALIGN', (2, 1), (2, -2), 'LEFT'),    # Tipo
        ('ALIGN', (3, 1), (-1, -2), 'RIGHT'),  # Valores
        
        # Linha de total
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFD966')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 9),
        ('ALIGN', (2, -1), (2, -1), 'RIGHT'),
        ('ALIGN', (3, -1), (-1, -1), 'RIGHT'),
        
        # Bordas
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#003366')),
        ('LINEBELOW', (0, 0), (-1, 0), 1.5, colors.HexColor('#003366')),
        ('LINEABOVE', (0, -1), (-1, -1), 1.5, colors.HexColor('#003366')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        
        # Zebrado
        *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F5F5F5')) 
          for i in range(2, len(debitos_data)-1, 2)]
    ]))
    
    elements.append(debitos_table)
    elements.append(Spacer(1, 0.7*cm))
    
    # Resumo dos débitos (box estilo DCTFWeb)
    resumo_data = [
        ['RESUMO DOS DÉBITOS', ''],
        ['Total de Tributos Declarados:', f"{len(detalhes)} competência(s)"],
        ['Valor Original dos Débitos:', f"R$ {total_original:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Juros e Encargos (SELIC):', f"R$ {total_juros:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['Multas:', f"R$ {total_multa:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
        ['TOTAL A RECOLHER:', f"R$ {total_devido:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')],
    ]
    
    resumo_table = Table(resumo_data, colWidths=[10*cm, 7*cm])
    resumo_table.setStyle(TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('SPAN', (0, 0), (-1, 0)),
        ('LEFTPADDING', (0, 0), (-1, 0), 6),
        
        # Labels
        ('BACKGROUND', (0, 1), (0, -2), colors.HexColor('#E8E8E8')),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -2), 9),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        
        # Linha TOTAL
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFD966')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 11),
        
        # Bordas
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#003366')),
        ('LINEABOVE', (0, -1), (-1, -1), 1.5, colors.HexColor('#003366')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    
    elements.append(resumo_table)
    elements.append(Spacer(1, 1*cm))
    
    # Data e hora da geração
    data_geracao = datetime.now().strftime('%d/%m/%Y às %H:%M:%S')
    rodape_style = ParagraphStyle(
        'Rodape',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f'Documento gerado em {data_geracao}', rodape_style))
    elements.append(Paragraph('Este documento não tem validade jurídica perante a Receita Federal', rodape_style))
    
    # Gerar PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer.getvalue()
