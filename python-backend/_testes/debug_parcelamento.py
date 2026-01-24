"""
Script para debugar parcelamento
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import IdeTrab, ParcelamentoCRIRRF, parcelamento

db = SessionLocal()

# Buscar trabalhador - tentar diferentes formatos de CPF
cpf_formats = ['838.334.479-15', '83833447915']
t = None
for cpf in cpf_formats:
    t = db.query(IdeTrab).filter(IdeTrab.cpfTrab == cpf).first()
    if t:
        print(f'Encontrado com CPF: {cpf}')
        break

if not t:
    print('Trabalhador não encontrado!')
    # Listar todos os trabalhadores
    todos = db.query(IdeTrab).all()
    print(f'Total de trabalhadores: {len(todos)}')
    for tt in todos:
        print(f'  - CPF: {tt.cpfTrab}')
    db.close()
    exit()

print(f'Trabalhador ID: {t.id}, has_installment: {t.has_installment}')
print()

# Buscar na tabela ParcelamentoCRIRRF
parcelas_crirrf = db.query(ParcelamentoCRIRRF).filter(ParcelamentoCRIRRF.ide_trab_id == t.id).all()
print(f'ParcelamentoCRIRRF: {len(parcelas_crirrf)} registros')
for p in parcelas_crirrf:
    print(f'  - Parcela {p.nro_parcela}: {p.per_apur_pgto}')

print()

# Buscar na tabela parcelamento
parcelas = db.query(parcelamento).filter(parcelamento.cpf == '83833447915').all()
print(f'parcelamento: {len(parcelas)} registros')
for p in parcelas:
    print(f'  - Parcela {p.nroParcela}: {p.perApurPgto}')

db.close()
