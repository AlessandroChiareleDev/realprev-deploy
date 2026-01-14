from database import SessionLocal
from models import RetornoS5501

db = SessionLocal()
try:
    r = db.query(RetornoS5501).first()
    if r:
        print(f'\n📊 Retorno S-5501 ID: {r.id}')
        print(f'Total IRRF: {r.total_irrf}')
        print(f'Total Períodos: {len(r.tributos)}')
        print(f'\n📋 Detalhamento por período:')
        for t in r.tributos:
            print(f'  📅 {t.per_ref}: {len(t.contribuicoes)} contrib, {len(t.irrf)} irrf')
            for ir in t.irrf:
                print(f'      💰 IRRF: {ir.tp_cr} = R$ {ir.vr_cr}')
    else:
        print('❌ Nenhum retorno encontrado')
finally:
    db.close()
