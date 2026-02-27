"""
Extrai dados fiscais (CST, Valor Total do Item, Base PIS/Pasep, Base COFINS,
Valor PIS/PASEP, Valor COFINS) de 12 PDFs e consolida em Excel agrupando por CST.
"""

import pdfplumber
import pandas as pd
from pathlib import Path
from collections import defaultdict

PDF_DIR = Path(r"C:\Dev\Projeto\docs\pdf\Kolussus")
OUTPUT_FILE = PDF_DIR / "Kolussus_Consolidado_CST.xlsx"

METRIC_ROWS = {
    0: "Valor COFINS",
    1: "Valor PIS/PASEP",
    2: "Base de Cálculo COFINS *",
    3: "Base de Cálculo PIS/Pasep *",
    4: "Valor Total do Item",
    5: "CST",  # CST row (identifier, not a metric)
}

# Desired column order in the output
METRIC_COLS = [
    "Valor Total do Item",
    "Base de Cálculo PIS/Pasep *",
    "Base de Cálculo COFINS *",
    "Valor PIS/PASEP",
    "Valor COFINS",
]


def reverse_text(text: str) -> str:
    """Reverse mirrored text from the PDF."""
    if text is None:
        return ""
    return text[::-1]


def parse_brazilian_number(text: str) -> float:
    """Parse a Brazilian formatted number (e.g., '4.033.208,00') to float."""
    if not text or text.strip() == "":
        return 0.0
    # Remove thousands separator (.) and replace decimal comma with dot
    cleaned = text.strip().replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def extract_pdf_data(pdf_path: Path) -> list[dict]:
    """
    Extract CST data from a single PDF file.
    Returns a list of dicts with CST code and metric values.
    """
    results = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            if not tables:
                continue

            table = tables[0]  # One table per page
            if len(table) < 6:
                print(f"  WARNING: Table in {pdf_path.name} has only {len(table)} rows, expected 6")
                continue

            num_cols = len(table[0])

            # Row 5 = CST codes (reversed)
            cst_row = table[5]
            # Data columns start at index 3
            data_start = 3 if num_cols > 3 else 2

            for col_idx in range(data_start, num_cols):
                raw_cst = cst_row[col_idx]
                if raw_cst is None:
                    continue

                reversed_cst = reverse_text(raw_cst.replace("\n", " ").strip())

                # Skip TOTAL columns (contain "TOTAL")
                if "TOTAL" in reversed_cst.upper():
                    continue

                cst_code = reversed_cst.strip()

                # Extract metric values for this column
                row_data = {"CST": cst_code}
                for row_idx in range(5):  # Rows 0-4 (metrics)
                    metric_name = METRIC_ROWS[row_idx]
                    raw_value = table[row_idx][col_idx] if col_idx < len(table[row_idx]) else None
                    if raw_value is None:
                        row_data[metric_name] = 0.0
                    else:
                        reversed_value = reverse_text(raw_value.replace("\n", "").strip())
                        row_data[metric_name] = parse_brazilian_number(reversed_value)

                results.append(row_data)

    return results


def format_brazilian(value: float) -> str:
    """Format a float as Brazilian currency string."""
    if value == 0:
        return "0,00"
    # Format with 2 decimal places
    formatted = f"{value:,.2f}"
    # Convert from US format to Brazilian: swap , and .
    formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
    return formatted


def main():
    all_data = []
    detail_data = []

    print("=" * 60)
    print("EXTRAÇÃO DE DADOS FISCAIS - PDFs Kolussus")
    print("=" * 60)

    for month_num in range(1, 13):
        fname = f"{month_num:02d}.pdf"
        pdf_path = PDF_DIR / fname
        if not pdf_path.exists():
            print(f"  AVISO: {fname} não encontrado, pulando...")
            continue

        print(f"\nProcessando {fname}...")
        rows = extract_pdf_data(pdf_path)

        for row in rows:
            row["Arquivo"] = fname
            row["Mês"] = month_num
            detail_data.append(row)
            all_data.append(row)

        # Print summary for this file
        for row in rows:
            print(f"  CST {row['CST']:>3s}: Valor Total = {format_brazilian(row['Valor Total do Item']):>20s} | "
                  f"PIS = {format_brazilian(row['Valor PIS/PASEP']):>15s} | "
                  f"COFINS = {format_brazilian(row['Valor COFINS']):>15s}")

    if not all_data:
        print("\nNenhum dado extraído!")
        return

    # --- Consolidation by CST ---
    print("\n" + "=" * 60)
    print("CONSOLIDAÇÃO POR CST (SOMA DOS 12 MESES)")
    print("=" * 60)

    consolidated = defaultdict(lambda: {m: 0.0 for m in METRIC_COLS})
    for row in all_data:
        cst = row["CST"]
        for metric in METRIC_COLS:
            consolidated[cst][metric] += row.get(metric, 0.0)

    # Sort CSTs numerically
    sorted_csts = sorted(consolidated.keys(), key=lambda x: int(x) if x.isdigit() else 999)

    # Build consolidated DataFrame
    consolidated_rows = []
    for cst in sorted_csts:
        entry = {"CST": cst}
        entry.update(consolidated[cst])
        consolidated_rows.append(entry)
        print(f"  CST {cst:>3s}: Valor Total = {format_brazilian(consolidated[cst]['Valor Total do Item']):>20s} | "
              f"Base PIS = {format_brazilian(consolidated[cst]['Base de Cálculo PIS/Pasep *']):>20s} | "
              f"Base COFINS = {format_brazilian(consolidated[cst]['Base de Cálculo COFINS *']):>20s} | "
              f"PIS = {format_brazilian(consolidated[cst]['Valor PIS/PASEP']):>15s} | "
              f"COFINS = {format_brazilian(consolidated[cst]['Valor COFINS']):>15s}")

    # Add TOTAL row
    total_row = {"CST": "TOTAL"}
    for metric in METRIC_COLS:
        total_row[metric] = sum(consolidated[cst][metric] for cst in sorted_csts)
    consolidated_rows.append(total_row)

    print(f"\n  {'TOTAL':>7s}: Valor Total = {format_brazilian(total_row['Valor Total do Item']):>20s} | "
          f"Base PIS = {format_brazilian(total_row['Base de Cálculo PIS/Pasep *']):>20s} | "
          f"Base COFINS = {format_brazilian(total_row['Base de Cálculo COFINS *']):>20s} | "
          f"PIS = {format_brazilian(total_row['Valor PIS/PASEP']):>15s} | "
          f"COFINS = {format_brazilian(total_row['Valor COFINS']):>15s}")

    df_consolidated = pd.DataFrame(consolidated_rows, columns=["CST"] + METRIC_COLS)

    # --- Detail DataFrame (per file per CST) ---
    df_detail = pd.DataFrame(detail_data, columns=["Arquivo", "Mês", "CST"] + METRIC_COLS)
    df_detail = df_detail.sort_values(by=["Mês", "CST"]).reset_index(drop=True)

    # --- Pivot table: CST x Month ---
    pivot_rows = []
    for cst in sorted_csts:
        for metric in METRIC_COLS:
            pivot_entry = {"CST": cst, "Métrica": metric}
            for month_num in range(1, 13):
                month_key = f"{month_num:02d}"
                value = 0.0
                for row in all_data:
                    if row["CST"] == cst and row["Mês"] == month_num:
                        value = row.get(metric, 0.0)
                        break
                pivot_entry[month_key] = value
            # Add total column
            pivot_entry["TOTAL"] = sum(pivot_entry[f"{m:02d}"] for m in range(1, 13))
            pivot_rows.append(pivot_entry)

    df_pivot = pd.DataFrame(pivot_rows)

    # --- Write to Excel ---
    print(f"\nGerando Excel: {OUTPUT_FILE}")

    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        # Sheet 1: Consolidated by CST
        df_consolidated.to_excel(writer, sheet_name="Consolidado por CST", index=False)

        # Sheet 2: Detail per file
        df_detail.to_excel(writer, sheet_name="Detalhe por Arquivo", index=False)

        # Sheet 3: Pivot CST x Month
        df_pivot.to_excel(writer, sheet_name="CST x Mês (Pivot)", index=False)

        # Format columns width
        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            for col in ws.columns:
                max_length = 0
                col_letter = col[0].column_letter
                for cell in col:
                    try:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    except Exception:
                        pass
                adjusted_width = min(max_length + 2, 35)
                ws.column_dimensions[col_letter].width = adjusted_width

            # Format number columns as Brazilian currency
            from openpyxl.styles import numbers
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    if isinstance(cell.value, float):
                        cell.number_format = '#,##0.00'

    print(f"\n✅ Excel gerado com sucesso: {OUTPUT_FILE}")
    print(f"   - Aba 'Consolidado por CST': Soma por código CST")
    print(f"   - Aba 'Detalhe por Arquivo': Dados de cada PDF")
    print(f"   - Aba 'CST x Mês (Pivot)': Visão cruzada CST x Mês")


if __name__ == "__main__":
    main()
