import csv
import os

CSV_FILE = 'CNAE.txt'

def check_cnae_duplicates():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, CSV_FILE)

    if not os.path.exists(file_path):
        print(f"Erro: O arquivo CSV de dados '{CSV_FILE}' não foi encontrado em {file_path}")
        return

    seen_keys = set()
    duplicates = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # Skip header

        for i, row in enumerate(reader):
            if not row or len(row) < 5:
                continue
            
            codcnae = row[0].strip()
            codfpas = row[2].strip()
            
            key = (codcnae, codfpas)
            
            if key in seen_keys:
                duplicates.append((i + 2, row)) # +2 for header and 0-based index
            else:
                seen_keys.add(key)
    
    if duplicates:
        print(f"Found {len(duplicates)} duplicate entries in {CSV_FILE} based on (codcnae, codfpas):")
        for line_num, row_data in duplicates:
            print(f"  Line {line_num}: {row_data}")
    else:
        print(f"No duplicate entries found in {CSV_FILE} based on (codcnae, codfpas).")

if __name__ == "__main__":
    check_cnae_duplicates()
