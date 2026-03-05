"""
Converte PDFs 'Relatório Situação Fiscal' (TNT Mercúrio e FEDEX) para Excel.
Extrai todos os débitos da seção Pendência - Débito (SIEF) e gera:
  - Aba 'Dados' com colunas: Receita, PA/Exerc., Dt. Vcto, Vl. Original,
    Sdo. Devedor, Multa, Juros, Sdo. Dev. Cons.
  - Aba 'Resumo por Processo' com totais agrupados por processo
  - Aba 'Resumo por PA_Exerc' com totais agrupados por PA/Exercício
  - Aba 'Resumo por Dt_Vcto' com totais agrupados por Data de Vencimento
  - Aba 'Processo x PA_Exerc' com cruzamento
"""

import re
import sys
import pdfplumber
import pandas as pd
from pathlib import Path


PDF_DIR = Path(r"C:\Dev\Projeto\docs\pdf")

# PDF files to process
PDF_FILES = [
    PDF_DIR / "TNT MERCURIO Relatorio Situacao Fiscal-95591723000119- Emitido em 18.02.2026.pdf",
    PDF_DIR / "FEDEX- Relatorio Situacao Fiscal-10970887000102- Emitido em 10.02.2026.pdf",
]

RE_PROCESSO = re.compile(
    r"Número do Processo/Demanda Trabalhista:\s*(\d+)\s*-\s*DCTFWEB\s*Reclamatória\s*Trabalhista:\s*(\d{2}/\d{4})",
    re.S,
)

RE_DADOS = re.compile(
    r"^(\d{4}-\d{2})\s*-\s*(.+?)\s+(\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+(DEVEDOR|CREDOR|ZERO)"
)

# Colunas desejadas na aba Dados (ordem final)
COLUNAS_DADOS = [
    'Processo', 'Competência', 'Receita', 'PA/Exerc.', 'Dt. Vcto',
    'Vl. Original', 'Sdo. Devedor', 'Multa', 'Juros', 'Sdo. Dev. Cons.',
]


def parse_valor(s: str) -> float:
    """Converte '1.234,56' para float 1234.56"""
    return float(s.replace('.', '').replace(',', '.'))


def extract_data(pdf_path) -> list[dict]:
    records = []
    # Buffer para linhas de dados que ainda não têm processo atribuído
    pending = []

    print(f"Abrindo PDF: {pdf_path}")
    pdf = pdfplumber.open(pdf_path)
    total_pages = len(pdf.pages)
    print(f"Total de páginas: {total_pages}")

    for page_num, page in enumerate(pdf.pages, 1):
        if page_num % 50 == 0:
            print(f"  Processando página {page_num}/{total_pages}...")

        text = page.extract_text()
        if not text:
            continue

        lines = text.split('\n')
        for line in lines:
            line = line.strip()

            # Check for data row (vem ANTES da linha do processo no PDF)
            m_dados = RE_DADOS.match(line)
            if m_dados:
                cod_receita = m_dados.group(1)
                desc_receita = m_dados.group(2).strip()

                pending.append({
                    'Processo': '',
                    'Competência': '',
                    'DCTFWEB': '',
                    'Receita': f"{cod_receita} - {desc_receita}",
                    'PA/Exerc.': m_dados.group(3),
                    'Dt. Vcto': m_dados.group(4),
                    'Vl. Original': parse_valor(m_dados.group(5)),
                    'Sdo. Devedor': parse_valor(m_dados.group(6)),
                    'Multa': parse_valor(m_dados.group(7)),
                    'Juros': parse_valor(m_dados.group(8)),
                    'Sdo. Dev. Cons.': parse_valor(m_dados.group(9)),
                    'Situacao': m_dados.group(10),
                    'Pagina': page_num,
                })
                continue

            # Check for processo header (vem DEPOIS dos dados no PDF)
            m_proc = RE_PROCESSO.search(line)
            if m_proc:
                processo = m_proc.group(1)
                dctfweb = m_proc.group(2)
                # Atribuir processo/competência aos registros pendentes
                for rec in pending:
                    rec['Processo'] = processo
                    rec['Competência'] = dctfweb
                    rec['DCTFWEB'] = dctfweb
                records.extend(pending)
                pending = []

    # Se sobraram registros pendentes sem processo (última página)
    if pending:
        records.extend(pending)

    pdf.close()
    return records


def create_excel(records, output_path):
    df_full = pd.DataFrame(records)
    print(f"\nTotal de registros extraídos: {len(df_full)}")

    if df_full.empty:
        print("ATENÇÃO: Nenhum registro encontrado!")
        return

    # DataFrame com colunas solicitadas para a aba Dados
    df = df_full[COLUNAS_DADOS].copy()

    print(f"Receitas distintas: {df['Receita'].nunique()}")
    print(f"PA/Exerc. distintos: {df['PA/Exerc.'].nunique()}")
    print(f"Dt. Vcto distintos: {df['Dt. Vcto'].nunique()}")
    print(f"Total Sdo. Dev. Cons.: {df['Sdo. Dev. Cons.'].sum():,.2f}")

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # --- Aba Dados ---
        df.to_excel(writer, sheet_name='Dados', index=False)
        ws = writer.sheets['Dados']
        col_widths = {
            'A': 25,  # Processo
            'B': 14,  # Competência
            'C': 35,  # Receita
            'D': 12,  # PA/Exerc.
            'E': 14,  # Dt. Vcto
            'F': 16,  # Vl. Original
            'G': 16,  # Sdo. Devedor
            'H': 16,  # Multa
            'I': 16,  # Juros
            'J': 18,  # Sdo. Dev. Cons.
        }
        for col, w in col_widths.items():
            ws.column_dimensions[col].width = w

        # --- Resumo por Processo ---
        resumo_proc = (
            df_full.groupby('Processo')
            .agg(
                Qtd_Registros=('Sdo. Dev. Cons.', 'count'),
                Total_Vl_Original=('Vl. Original', 'sum'),
                Total_Sdo_Devedor=('Sdo. Devedor', 'sum'),
                Total_Multa=('Multa', 'sum'),
                Total_Juros=('Juros', 'sum'),
                Total_Sdo_Dev_Cons=('Sdo. Dev. Cons.', 'sum'),
            )
            .reset_index()
            .sort_values('Total_Sdo_Dev_Cons', ascending=False)
        )
        resumo_proc.to_excel(writer, sheet_name='Resumo por Processo', index=False)
        ws2 = writer.sheets['Resumo por Processo']
        ws2.column_dimensions['A'].width = 25
        for col in ('B', 'C', 'D', 'E', 'F', 'G'):
            ws2.column_dimensions[col].width = 20

        # --- Resumo por PA/Exerc ---
        resumo_pa = (
            df_full.groupby('PA/Exerc.')
            .agg(
                Qtd_Registros=('Sdo. Dev. Cons.', 'count'),
                Total_Vl_Original=('Vl. Original', 'sum'),
                Total_Sdo_Devedor=('Sdo. Devedor', 'sum'),
                Total_Multa=('Multa', 'sum'),
                Total_Juros=('Juros', 'sum'),
                Total_Sdo_Dev_Cons=('Sdo. Dev. Cons.', 'sum'),
            )
            .reset_index()
            .sort_values('PA/Exerc.')
        )
        resumo_pa.to_excel(writer, sheet_name='Resumo por PA_Exerc', index=False)
        ws3 = writer.sheets['Resumo por PA_Exerc']
        ws3.column_dimensions['A'].width = 12
        for col in ('B', 'C', 'D', 'E', 'F', 'G'):
            ws3.column_dimensions[col].width = 20

        # --- Resumo por Dt. Vcto ---
        resumo_vcto = (
            df_full.groupby('Dt. Vcto')
            .agg(
                Qtd_Registros=('Sdo. Dev. Cons.', 'count'),
                Total_Vl_Original=('Vl. Original', 'sum'),
                Total_Sdo_Devedor=('Sdo. Devedor', 'sum'),
                Total_Multa=('Multa', 'sum'),
                Total_Juros=('Juros', 'sum'),
                Total_Sdo_Dev_Cons=('Sdo. Dev. Cons.', 'sum'),
            )
            .reset_index()
            .sort_values('Dt. Vcto')
        )
        resumo_vcto.to_excel(writer, sheet_name='Resumo por Dt_Vcto', index=False)
        ws4 = writer.sheets['Resumo por Dt_Vcto']
        ws4.column_dimensions['A'].width = 14
        for col in ('B', 'C', 'D', 'E', 'F', 'G'):
            ws4.column_dimensions[col].width = 20

        # --- Processo x PA/Exerc ---
        resumo_cross = (
            df_full.groupby(['Processo', 'PA/Exerc.'])
            .agg(
                Qtd_Registros=('Sdo. Dev. Cons.', 'count'),
                Total_Vl_Original=('Vl. Original', 'sum'),
                Total_Sdo_Dev_Cons=('Sdo. Dev. Cons.', 'sum'),
            )
            .reset_index()
            .sort_values(['Processo', 'PA/Exerc.'])
        )
        resumo_cross.to_excel(writer, sheet_name='Processo x PA_Exerc', index=False)
        ws5 = writer.sheets['Processo x PA_Exerc']
        ws5.column_dimensions['A'].width = 25
        ws5.column_dimensions['B'].width = 12
        for col in ('C', 'D', 'E'):
            ws5.column_dimensions[col].width = 20

    print(f"\nArquivo Excel gerado: {output_path}")


if __name__ == '__main__':
    for pdf_path in PDF_FILES:
        if not pdf_path.exists():
            print(f"ERRO: Arquivo não encontrado: {pdf_path}")
            continue

        # Generate output filename from PDF name
        stem = pdf_path.stem.replace(' ', '_').replace('-', '_')
        output_path = pdf_path.parent / f"{stem}.xlsx"

        print(f"\n{'='*60}")
        print(f"Processando: {pdf_path.name}")
        print(f"{'='*60}")
        records = extract_data(pdf_path)
        create_excel(records, output_path)
