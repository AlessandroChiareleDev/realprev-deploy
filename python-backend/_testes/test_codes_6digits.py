from esocial.xml_generator import generate_s2501_xml
from database import SessionLocal
import re

db = SessionLocal()
xml, info = generate_s2501_xml('80804799253', '0000389-04.2025.5.08.0117', db)
db.close()

# Extrair códigos tpCR do XML
codes = re.findall(r'tpCR="(\d+)"', xml)
unique_codes = sorted(set(codes))

print('Códigos tpCR encontrados no XML:')
for code in unique_codes:
    print(f'  {code} ({len(code)} dígitos)')

print(f'\nTotal de ocorrências: {len(codes)}')
print(f'Códigos únicos: {len(unique_codes)}')

# Verificar se todos têm 6 dígitos
all_6_digits = all(len(c) == 6 for c in unique_codes)
print(f'\nTodos os códigos têm 6 dígitos: {all_6_digits}')
