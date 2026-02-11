# 📄 Especificação: Geração de Relatório de Guia de Pagamento (PDF)

**Data**: 04/02/2026  
**Referência**: `guia_pagamento_10006461220235020323_202602.pdf`  
**Escopo**: Relatórios de Correção Monetária (100%, Parcelado, Manual)

---

## 🎯 Objetivo

Gerar PDF de Guia de Pagamento baseado no formato de referência, aplicável para:
- ✅ Cálculo Automático 100%
- ✅ Cálculo Parcelado
- ✅ Lançamento Manual

---

## 📋 Estrutura do Relatório (Baseado no PDF de Referência)

### 📌 Seções Principais

1. **Cabeçalho**
   - Logotipo/Identificação do Sistema
   - Título: "GUIA DE PAGAMENTO"
   - Número do documento
   - Data de emissão

2. **Dados do Processo**
   - Número do Processo Trabalhista
   - Vara/Tribunal
   - CPF do Trabalhador
   - Nome do Trabalhador

3. **Dados do Empregador**
   - CNPJ/CPF
   - Razão Social/Nome
   - Endereço

4. **Tabela de Débitos** (Principal)
   - Competência (Mês/Ano)
   - Data de Vencimento Original
   - Valor Principal
   - Correção SELIC
   - Multa
   - Juros (se aplicável)
   - Total Corrigido

5. **Totalizadores**
   - Total de Valores Principais
   - Total de Correção SELIC
   - Total de Multas
   - **TOTAL GERAL A PAGAR**

6. **Informações de Pagamento**
   - Código de Receita
   - Código FPAS
   - Código Terceiros
   - Forma de Pagamento (GPS, DARF, etc.)

7. **Rodapé**
   - Data e hora de emissão
   - Observações/Avisos legais
   - Sistema emissor

---

## 🛠️ Implementação Técnica

### Tecnologias Recomendadas

**Frontend (React)**:
```bash
npm install jspdf jspdf-autotable
```

**Backend (Python/FastAPI)**:
```bash
pip install reportlab PyPDF2
```

---

## 📝 Exemplo de Implementação - Frontend (React)

### 1. Instalação
```bash
cd frontend
npm install jspdf jspdf-autotable
```

### 2. Código - Gerador de PDF

**Arquivo**: `frontend/src/utils/pdfGenerator.js`

```javascript
import jsPDF from 'jspdf';
import 'jspdf-autotable';

export const gerarGuiaPagamento = (dados, tipo = 'resumo') => {
  const doc = new jsPDF();
  
  // CABEÇALHO
  doc.setFontSize(16);
  doc.setFont('helvetica', 'bold');
  doc.text('GUIA DE PAGAMENTO', 105, 20, { align: 'center' });
  
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.text(`Documento: ${dados.numero_documento}`, 105, 28, { align: 'center' });
  doc.text(`Emissão: ${new Date().toLocaleDateString('pt-BR')}`, 105, 34, { align: 'center' });
  
  // LINHA SEPARADORA
  doc.setDrawColor(102, 126, 234); // #667eea
  doc.setLineWidth(0.5);
  doc.line(20, 38, 190, 38);
  
  // DADOS DO PROCESSO
  let y = 45;
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.text('Dados do Processo:', 20, y);
  
  doc.setFontSize(9);
  doc.setFont('helvetica', 'normal');
  y += 6;
  doc.text(`Processo Trabalhista: ${dados.numero_processo}`, 20, y);
  y += 5;
  doc.text(`Trabalhador: ${dados.nome_trabalhador} (CPF: ${dados.cpf_trabalhador})`, 20, y);
  y += 5;
  doc.text(`Vara: ${dados.vara || 'N/A'}`, 20, y);
  
  // DADOS DO EMPREGADOR
  y += 10;
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.text('Dados do Empregador:', 20, y);
  
  doc.setFontSize(9);
  doc.setFont('helvetica', 'normal');
  y += 6;
  doc.text(`CNPJ/CPF: ${dados.cnpj_empregador}`, 20, y);
  y += 5;
  doc.text(`Razão Social: ${dados.razao_social}`, 20, y);
  
  // TABELA DE DÉBITOS
  y += 10;
  
  const tableData = dados.correcoes.map((item, index) => [
    (index + 1).toString(),
    item.competencia || '-',
    item.dt_vencimento || '-',
    `R$ ${item.vlr_devido?.toFixed(2) || '0.00'}`,
    `R$ ${item.vlr_selic?.toFixed(2) || '0.00'}`,
    `R$ ${item.vlr_multa?.toFixed(2) || '0.00'}`,
    `R$ ${item.vlr_total_corrigido?.toFixed(2) || '0.00'}`
  ]);
  
  doc.autoTable({
    startY: y,
    head: [['#', 'Competência', 'Vencimento', 'Valor Principal', 'SELIC', 'Multa', 'Total Corrigido']],
    body: tableData,
    theme: 'grid',
    headStyles: {
      fillColor: [102, 126, 234], // #667eea
      textColor: 255,
      fontStyle: 'bold',
      fontSize: 9
    },
    bodyStyles: {
      fontSize: 8
    },
    alternateRowStyles: {
      fillColor: [245, 245, 245]
    },
    columnStyles: {
      0: { cellWidth: 10, halign: 'center' },
      1: { cellWidth: 25 },
      2: { cellWidth: 25 },
      3: { cellWidth: 30, halign: 'right' },
      4: { cellWidth: 25, halign: 'right' },
      5: { cellWidth: 25, halign: 'right' },
      6: { cellWidth: 30, halign: 'right', fontStyle: 'bold' }
    }
  });
  
  // TOTALIZADORES
  y = doc.lastAutoTable.finalY + 10;
  
  const totais = dados.totais || calcularTotais(dados.correcoes);
  
  doc.setFillColor(240, 147, 251); // #f093fb
  doc.rect(120, y, 70, 35, 'F');
  
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(9);
  doc.setFont('helvetica', 'bold');
  y += 6;
  doc.text('RESUMO FINANCEIRO', 155, y, { align: 'center' });
  
  doc.setFontSize(8);
  doc.setFont('helvetica', 'normal');
  y += 6;
  doc.text(`Valor Principal: R$ ${totais.total_devido?.toFixed(2)}`, 125, y);
  y += 5;
  doc.text(`Correção SELIC: R$ ${totais.total_selic?.toFixed(2)}`, 125, y);
  y += 5;
  doc.text(`Multa: R$ ${totais.total_multa?.toFixed(2)}`, 125, y);
  
  y += 7;
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.text(`TOTAL A PAGAR: R$ ${totais.total_geral?.toFixed(2)}`, 125, y);
  
  // INFORMAÇÕES DE PAGAMENTO
  doc.setTextColor(0, 0, 0);
  y += 15;
  doc.setFontSize(10);
  doc.setFont('helvetica', 'bold');
  doc.text('Informações para Pagamento:', 20, y);
  
  doc.setFontSize(8);
  doc.setFont('helvetica', 'normal');
  y += 6;
  doc.text(`Código de Receita: ${dados.cod_receita || 'N/A'}`, 20, y);
  y += 5;
  doc.text(`Código FPAS: ${dados.cod_fpas || 'N/A'}`, 20, y);
  y += 5;
  doc.text(`Código Terceiros: ${dados.cod_terc || 'N/A'}`, 20, y);
  
  // RODAPÉ
  const pageCount = doc.internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(7);
    doc.setTextColor(128, 128, 128);
    doc.text(
      `Sistema eSocial S-2501 | Emitido em: ${new Date().toLocaleString('pt-BR')} | Página ${i} de ${pageCount}`,
      105,
      285,
      { align: 'center' }
    );
  }
  
  // SALVAR
  const nomeArquivo = `guia_pagamento_${dados.numero_processo}_${new Date().getTime()}.pdf`;
  doc.save(nomeArquivo);
};

// Função auxiliar para calcular totais
const calcularTotais = (correcoes) => {
  return correcoes.reduce((acc, item) => ({
    total_devido: (acc.total_devido || 0) + (item.vlr_devido || 0),
    total_selic: (acc.total_selic || 0) + (item.vlr_selic || 0),
    total_multa: (acc.total_multa || 0) + (item.vlr_multa || 0),
    total_geral: (acc.total_geral || 0) + (item.vlr_total_corrigido || 0)
  }), { total_devido: 0, total_selic: 0, total_multa: 0, total_geral: 0 });
};
```

### 3. Integração no Componente de Relatórios

**Arquivo**: `frontend/src/pages/Relatorios/CorrecaoMonetariaReport.jsx`

```javascript
import { gerarGuiaPagamento } from '../../utils/pdfGenerator';

// No método exportPDF:
const exportPDF = () => {
  if (!data) {
    alert('Nenhum dado para exportar');
    return;
  }
  
  const dadosParaPDF = {
    numero_documento: `GP-${processoId}-${new Date().getTime()}`,
    numero_processo: processoId,
    nome_trabalhador: data.nome_trabalhador || 'N/A',
    cpf_trabalhador: data.cpf_trabalhador || 'N/A',
    vara: data.vara || 'N/A',
    cnpj_empregador: data.cnpj_empregador || 'N/A',
    razao_social: data.razao_social || 'N/A',
    cod_receita: data.cod_receita || 'N/A',
    cod_fpas: data.cod_fpas || 'N/A',
    cod_terc: data.cod_terc || 'N/A',
    correcoes: reportType === 'resumo' ? data.correcoes : data,
    totais: data.totais
  };
  
  gerarGuiaPagamento(dadosParaPDF, reportType);
};
```

---

## 📊 Exemplo de Implementação - Backend (Python)

### 1. Instalação
```bash
cd python-backend
pip install reportlab
```

### 2. Código - Gerador de PDF

**Arquivo**: `python-backend/services/pdf_generator.py`

```python
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from datetime import datetime
import io

def gerar_guia_pagamento(dados_correcao: dict) -> bytes:
    """
    Gera PDF da Guia de Pagamento
    
    Args:
        dados_correcao: Dicionário com dados do processo e correções
    
    Returns:
        bytes: PDF em formato binário
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # CABEÇALHO
    titulo_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#667eea'),
        alignment=1  # Centralizado
    )
    
    story.append(Paragraph("GUIA DE PAGAMENTO", titulo_style))
    story.append(Spacer(1, 0.3*cm))
    
    # Informações básicas
    info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=9)
    story.append(Paragraph(f"Documento: GP-{dados_correcao['processo_id']}-{datetime.now().strftime('%Y%m%d')}", info_style))
    story.append(Paragraph(f"Emissão: {datetime.now().strftime('%d/%m/%Y %H:%M')}", info_style))
    story.append(Spacer(1, 0.5*cm))
    
    # DADOS DO PROCESSO
    subtitulo_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#764ba2')
    )
    
    story.append(Paragraph("Dados do Processo", subtitulo_style))
    story.append(Spacer(1, 0.2*cm))
    
    dados_processo = [
        [f"Processo: {dados_correcao.get('numero_processo', 'N/A')}"],
        [f"Trabalhador: {dados_correcao.get('nome_trabalhador', 'N/A')} (CPF: {dados_correcao.get('cpf_trabalhador', 'N/A')})"],
        [f"Vara: {dados_correcao.get('vara', 'N/A')}"]
    ]
    
    t_processo = Table(dados_processo, colWidths=[18*cm])
    t_processo.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f5f5')),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5)
    ]))
    
    story.append(t_processo)
    story.append(Spacer(1, 0.5*cm))
    
    # TABELA DE DÉBITOS
    story.append(Paragraph("Detalhamento dos Débitos", subtitulo_style))
    story.append(Spacer(1, 0.2*cm))
    
    # Cabeçalho da tabela
    table_data = [
        ['#', 'Competência', 'Vencimento', 'Valor Principal', 'SELIC', 'Multa', 'Total']
    ]
    
    # Dados
    totais = {
        'principal': 0,
        'selic': 0,
        'multa': 0,
        'total': 0
    }
    
    for idx, corr in enumerate(dados_correcao['correcoes'], 1):
        vlr_devido = corr.get('vlr_devido', 0)
        vlr_selic = corr.get('vlr_selic', 0)
        vlr_multa = corr.get('vlr_multa', 0)
        vlr_total = corr.get('vlr_total_corrigido', 0)
        
        totais['principal'] += vlr_devido
        totais['selic'] += vlr_selic
        totais['multa'] += vlr_multa
        totais['total'] += vlr_total
        
        table_data.append([
            str(idx),
            corr.get('competencia', '-'),
            corr.get('dt_vencimento', '-'),
            f"R$ {vlr_devido:.2f}",
            f"R$ {vlr_selic:.2f}",
            f"R$ {vlr_multa:.2f}",
            f"R$ {vlr_total:.2f}"
        ])
    
    # Linha de totais
    table_data.append([
        '', '', 'TOTAIS:',
        f"R$ {totais['principal']:.2f}",
        f"R$ {totais['selic']:.2f}",
        f"R$ {totais['multa']:.2f}",
        f"R$ {totais['total']:.2f}"
    ])
    
    t_debitos = Table(table_data, colWidths=[1*cm, 2.5*cm, 2.5*cm, 3*cm, 2.5*cm, 2.5*cm, 3*cm])
    t_debitos.setStyle(TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        
        # Corpo
        ('FONTSIZE', (0, 1), (-1, -2), 8),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f5f5f5')]),
        
        # Linha de totais
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f093fb')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 10),
        
        # Alinhamentos
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
        
        # Padding
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5)
    ]))
    
    story.append(t_debitos)
    story.append(Spacer(1, 0.5*cm))
    
    # TOTAL A PAGAR (Destaque)
    total_style = ParagraphStyle(
        'Total',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#667eea'),
        alignment=2  # Direita
    )
    
    story.append(Paragraph(f"<b>TOTAL A PAGAR: R$ {totais['total']:.2f}</b>", total_style))
    story.append(Spacer(1, 0.5*cm))
    
    # INFORMAÇÕES DE PAGAMENTO
    story.append(Paragraph("Informações para Pagamento", subtitulo_style))
    story.append(Spacer(1, 0.2*cm))
    
    info_pagto = [
        [f"Código de Receita: {dados_correcao.get('cod_receita', 'N/A')}"],
        [f"Código FPAS: {dados_correcao.get('cod_fpas', 'N/A')}"],
        [f"Código Terceiros: {dados_correcao.get('cod_terc', 'N/A')}"]
    ]
    
    t_pagto = Table(info_pagto, colWidths=[18*cm])
    t_pagto.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e3f2fd')),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5)
    ]))
    
    story.append(t_pagto)
    
    # Gerar PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer.getvalue()
```

### 3. Endpoint FastAPI

**Arquivo**: `python-backend/routes_correcao.py`

```python
from fastapi.responses import Response
from services.pdf_generator import gerar_guia_pagamento

@router.get("/manual/pdf/{processo_id}")
async def gerar_pdf_guia(processo_id: int, db: Session = Depends(get_db)):
    """Gera PDF da guia de pagamento"""
    
    # Buscar dados do processo
    correcoes = db.query(LancManuCorrec).filter(
        LancManuCorrec.evt_cont_proc_id == processo_id
    ).all()
    
    if not correcoes:
        raise HTTPException(status_code=404, detail="Processo não encontrado")
    
    # Montar dados
    dados_pdf = {
        'processo_id': processo_id,
        'numero_processo': correcoes[0].evt_cont_proc.ide_proc.nr_proc_trab,
        'nome_trabalhador': correcoes[0].evt_cont_proc.ide_trab.nm_trab,
        'cpf_trabalhador': correcoes[0].evt_cont_proc.ide_trab.cpf_trab,
        'correcoes': [
            {
                'competencia': c.per_apur,
                'dt_vencimento': c.dt_vencimento.strftime('%d/%m/%Y') if c.dt_vencimento else '-',
                'vlr_devido': float(c.vlr_devido or 0),
                'vlr_selic': float(c.vlr_selic or 0),
                'vlr_multa': float(c.vlr_multa or 0),
                'vlr_total_corrigido': float(c.vlr_total_corrigido or 0)
            }
            for c in correcoes
        ]
    }
    
    # Gerar PDF
    pdf_bytes = gerar_guia_pagamento(dados_pdf)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=guia_pagamento_{processo_id}.pdf"
        }
    )
```

---

## 📦 Estrutura de Dados Necessária

```typescript
interface GuiaPagamento {
  numero_documento: string;
  numero_processo: string;
  nome_trabalhador: string;
  cpf_trabalhador: string;
  vara?: string;
  cnpj_empregador: string;
  razao_social: string;
  cod_receita?: string;
  cod_fpas?: string;
  cod_terc?: string;
  
  correcoes: Array<{
    competencia: string;        // "YYYY-MM"
    dt_vencimento: string;       // "DD/MM/YYYY"
    vlr_devido: number;
    vlr_selic: number;
    vlr_multa: number;
    vlr_total_corrigido: number;
  }>;
  
  totais: {
    total_devido: number;
    total_selic: number;
    total_multa: number;
    total_geral: number;
  };
}
```

---

## 🎨 Layout e Formatação

### Cores Padrão
- **Primário**: #667eea (Azul)
- **Secundário**: #764ba2 (Roxo)
- **Destaque**: #f093fb (Rosa)
- **Texto**: #333333
- **Background**: #f5f5f5

### Margens
- Superior: 2cm
- Inferior: 2cm
- Esquerda: 2cm
- Direita: 2cm

### Fontes
- **Título**: Helvetica Bold, 16pt
- **Subtítulos**: Helvetica Bold, 11pt
- **Texto**: Helvetica, 9pt
- **Tabela Header**: Helvetica Bold, 9pt
- **Tabela Body**: Helvetica, 8pt

---

## ✅ Checklist de Implementação

- [ ] Instalar dependências (jspdf/reportlab)
- [ ] Criar arquivo `pdfGenerator.js` ou `pdf_generator.py`
- [ ] Implementar função `gerarGuiaPagamento()`
- [ ] Integrar no componente de Relatórios
- [ ] Testar com dados reais
- [ ] Validar layout (comparar com PDF de referência)
- [ ] Adicionar tratamento de erros
- [ ] Implementar para os 3 tipos (100%, Parcelado, Manual)
- [ ] Testar com diferentes volumes de dados
- [ ] Documentar uso

---

## 📌 Observações

1. **PDF de Referência**: `guia_pagamento_10006461220235020323_202602.pdf` (180KB)
2. **Padrão Unificado**: Mesmo formato para todos os tipos de cálculo
3. **Personalização**: Ajustar logo e dados da empresa conforme necessário
4. **Performance**: Para relatórios muito grandes, considerar paginação
5. **Segurança**: Validar permissões antes de gerar PDF

---

**Status**: 📝 Especificação Completa  
**Próximo Passo**: Implementar código no frontend  
**Prioridade**: Média  
**Estimativa**: 4-6 horas de desenvolvimento
