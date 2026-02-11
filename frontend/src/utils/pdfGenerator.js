import jsPDF from 'jspdf';
import 'jspdf-autotable';

/**
 * Gera PDF da Guia de Pagamento baseado no formato de referência
 * @param {Object} dados - Dados do processo e correções
 * @param {string} tipo - Tipo de relatório: 'resumo', 'detalhes' ou 'auto100'
 */
export const gerarGuiaPagamento = (dados, tipo = 'resumo') => {
  const doc = new jsPDF();
  
  // ========== CABEÇALHO ==========
  doc.setFontSize(18);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(102, 126, 234); // #667eea
  doc.text('GUIA DE PAGAMENTO', 105, 20, { align: 'center' });
  
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(80, 80, 80);
  doc.text(`Documento: GP-${dados.numero_processo}-${new Date().getTime()}`, 105, 28, { align: 'center' });
  doc.text(`Emissão: ${new Date().toLocaleDateString('pt-BR')} às ${new Date().toLocaleTimeString('pt-BR')}`, 105, 34, { align: 'center' });
  
  // Linha separadora
  doc.setDrawColor(102, 126, 234);
  doc.setLineWidth(0.5);
  doc.line(20, 38, 190, 38);
  
  // ========== DADOS DO PROCESSO ==========
  let y = 45;
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(118, 75, 162); // #764ba2
  doc.text('Dados do Processo', 20, y);
  
  doc.setFontSize(9);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(60, 60, 60);
  y += 6;
  doc.text(`Processo Trabalhista: ${dados.numero_processo || 'N/A'}`, 22, y);
  y += 5;
  doc.text(`Trabalhador: ${dados.nome_trabalhador || 'N/A'}`, 22, y);
  y += 5;
  doc.text(`CPF: ${formatarCPF(dados.cpf_trabalhador || '')}`, 22, y);
  y += 5;
  if (dados.vara) {
    doc.text(`Vara: ${dados.vara}`, 22, y);
    y += 5;
  }
  
  // ========== DADOS DO EMPREGADOR ==========
  y += 5;
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(118, 75, 162);
  doc.text('Dados do Empregador', 20, y);
  
  doc.setFontSize(9);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(60, 60, 60);
  y += 6;
  doc.text(`CNPJ/CPF: ${formatarCNPJ(dados.cnpj_empregador || '')}`, 22, y);
  y += 5;
  doc.text(`Razão Social: ${dados.razao_social || 'N/A'}`, 22, y);
  
  // ========== TABELA DE DÉBITOS ==========
  y += 10;
  
  const tableData = dados.correcoes.map((item, index) => [
    (index + 1).toString(),
    formatarCompetencia(item.competencia) || '-',
    item.dt_vencimento ? formatarData(item.dt_vencimento) : '-',
    formatarMoeda(item.vlr_devido || 0),
    formatarMoeda(item.vlr_selic || 0),
    formatarMoeda(item.vlr_multa || 0),
    formatarMoeda(item.vlr_total_corrigido || 0)
  ]);
  
  // Calcular totais
  const totais = dados.totais || calcularTotais(dados.correcoes);
  
  // Adicionar linha de totais
  tableData.push([
    '',
    '',
    'TOTAIS:',
    formatarMoeda(totais.total_devido),
    formatarMoeda(totais.total_selic),
    formatarMoeda(totais.total_multa),
    formatarMoeda(totais.total_geral)
  ]);
  
  doc.autoTable({
    startY: y,
    head: [['#', 'Competência', 'Vencimento', 'Valor Principal', 'SELIC', 'Multa', 'Total Corrigido']],
    body: tableData,
    theme: 'grid',
    headStyles: {
      fillColor: [102, 126, 234],
      textColor: 255,
      fontStyle: 'bold',
      fontSize: 9,
      halign: 'center'
    },
    bodyStyles: {
      fontSize: 8
    },
    alternateRowStyles: {
      fillColor: [245, 245, 245]
    },
    columnStyles: {
      0: { cellWidth: 10, halign: 'center' },
      1: { cellWidth: 25, halign: 'center' },
      2: { cellWidth: 25, halign: 'center' },
      3: { cellWidth: 28, halign: 'right' },
      4: { cellWidth: 25, halign: 'right' },
      5: { cellWidth: 25, halign: 'right' },
      6: { cellWidth: 32, halign: 'right', fontStyle: 'bold' }
    },
    didParseCell: function(data) {
      // Última linha (totais) com destaque
      if (data.row.index === tableData.length - 1) {
        data.cell.styles.fillColor = [240, 147, 251]; // #f093fb
        data.cell.styles.textColor = [255, 255, 255];
        data.cell.styles.fontStyle = 'bold';
        data.cell.styles.fontSize = 10;
      }
    }
  });
  
  // ========== TOTAL GERAL DESTAQUE ==========
  y = doc.lastAutoTable.finalY + 10;
  
  // Box colorido para o total
  doc.setFillColor(118, 75, 162); // #764ba2
  doc.roundedRect(120, y - 5, 70, 15, 3, 3, 'F');
  
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text(`TOTAL A PAGAR: ${formatarMoeda(totais.total_geral)}`, 155, y + 4, { align: 'center' });
  
  // ========== INFORMAÇÕES DE PAGAMENTO ==========
  y += 25;
  
  if (y > 250) {
    doc.addPage();
    y = 20;
  }
  
  doc.setTextColor(118, 75, 162);
  doc.setFontSize(11);
  doc.setFont('helvetica', 'bold');
  doc.text('Informações para Pagamento', 20, y);
  
  doc.setFontSize(9);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(60, 60, 60);
  y += 6;
  doc.text(`Código de Receita: ${dados.cod_receita || 'N/A'}`, 22, y);
  y += 5;
  doc.text(`Código FPAS: ${dados.cod_fpas || 'N/A'}`, 22, y);
  y += 5;
  doc.text(`Código Terceiros: ${dados.cod_terc || 'N/A'}`, 22, y);
  y += 5;
  doc.text(`Tipo de Cálculo: ${obterTipoCalculo(tipo)}`, 22, y);
  
  // ========== OBSERVAÇÕES ==========
  y += 10;
  doc.setFontSize(8);
  doc.setTextColor(100, 100, 100);
  doc.setFont('helvetica', 'italic');
  doc.text('* Valores corrigidos pela taxa SELIC conforme legislação vigente.', 20, y);
  y += 4;
  doc.text('* Este documento foi gerado eletronicamente e serve como guia para pagamento.', 20, y);
  
  // ========== RODAPÉ ==========
  const pageCount = doc.internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(7);
    doc.setTextColor(128, 128, 128);
    doc.setFont('helvetica', 'normal');
    doc.text(
      `Sistema eSocial S-2501 - Correção Monetária | Emitido em: ${new Date().toLocaleString('pt-BR')}`,
      105,
      285,
      { align: 'center' }
    );
    doc.text(
      `Página ${i} de ${pageCount}`,
      105,
      290,
      { align: 'center' }
    );
  }
  
  // ========== SALVAR ==========
  const nomeArquivo = `guia_pagamento_${dados.numero_processo}_${new Date().getTime()}.pdf`;
  doc.save(nomeArquivo);
  
  return nomeArquivo;
};

// ========== FUNÇÕES AUXILIARES ==========

const calcularTotais = (correcoes) => {
  return correcoes.reduce((acc, item) => ({
    total_devido: (acc.total_devido || 0) + (parseFloat(item.vlr_devido) || 0),
    total_selic: (acc.total_selic || 0) + (parseFloat(item.vlr_selic) || 0),
    total_multa: (acc.total_multa || 0) + (parseFloat(item.vlr_multa) || 0),
    total_geral: (acc.total_geral || 0) + (parseFloat(item.vlr_total_corrigido) || 0)
  }), { total_devido: 0, total_selic: 0, total_multa: 0, total_geral: 0 });
};

const formatarMoeda = (valor) => {
  const num = parseFloat(valor) || 0;
  return `R$ ${num.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.')}`;
};

const formatarCPF = (cpf) => {
  if (!cpf) return 'N/A';
  const cleaned = cpf.replace(/\D/g, '');
  if (cleaned.length === 11) {
    return cleaned.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  }
  return cpf;
};

const formatarCNPJ = (cnpj) => {
  if (!cnpj) return 'N/A';
  const cleaned = cnpj.replace(/\D/g, '');
  if (cleaned.length === 14) {
    return cleaned.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5');
  } else if (cleaned.length === 11) {
    return formatarCPF(cnpj);
  }
  return cnpj;
};

const formatarCompetencia = (competencia) => {
  if (!competencia) return 'N/A';
  // Se vier no formato YYYY-MM, converter para MM/YYYY
  const match = competencia.match(/(\d{4})-(\d{2})/);
  if (match) {
    return `${match[2]}/${match[1]}`;
  }
  return competencia;
};

const formatarData = (data) => {
  if (!data) return 'N/A';
  
  // Se já estiver no formato DD/MM/YYYY
  if (/\d{2}\/\d{2}\/\d{4}/.test(data)) {
    return data;
  }
  
  // Se vier no formato ISO (YYYY-MM-DD)
  try {
    const [ano, mes, dia] = data.split('T')[0].split('-');
    return `${dia}/${mes}/${ano}`;
  } catch (e) {
    return data;
  }
};

const obterTipoCalculo = (tipo) => {
  switch (tipo) {
    case 'resumo':
      return 'Resumo Geral';
    case 'detalhes':
      return 'Detalhamento Completo';
    case 'auto100':
      return 'Cálculo Automático 100%';
    default:
      return 'Não especificado';
  }
};

export default gerarGuiaPagamento;
