"""
Teste para validar agrupamento de InfoCRContrib por período
"""
from database import SessionLocal
from models import CalcTrib, InfoCRContrib, IdeTrab
from decimal import Decimal

session = SessionLocal()

# CPF teste
cpf_busca = '53268070841'

print("\n" + "="*70)
print("🧪 TESTE DE AGRUPAMENTO POR PERÍODO")
print("="*70)

# Buscar IdeTrab
ide_trab = session.query(IdeTrab).filter(IdeTrab.cpfTrab == cpf_busca).first()

if not ide_trab:
    print(f"\n❌ IdeTrab não encontrado para CPF {cpf_busca}")
else:
    print(f"\n✅ IdeTrab ID: {ide_trab.id}")
    
    # Buscar CalcTribs
    calc_tribs = session.query(CalcTrib).filter(
        CalcTrib.ide_trab_id == ide_trab.id
    ).order_by(
        # Ordenação cronológica correta
        CalcTrib.perRef
    ).all()
    
    print(f"\n📊 Períodos encontrados: {len(calc_tribs)}")
    print("\n" + "-"*70)
    
    for calc_trib in calc_tribs:
        # Buscar InfoCRContrib do período
        info_crs = session.query(InfoCRContrib).filter(
            InfoCRContrib.calc_trib_id == calc_trib.id
        ).all()
        
        if info_crs:
            # Somar todos os valores
            total_periodo = sum(Decimal(str(ic.vrCR)) for ic in info_crs)
            
            print(f"\n📅 Período: {calc_trib.perRef}")
            print(f"   Quantidade de InfoCRContrib: {len(info_crs)}")
            
            for ic in info_crs:
                print(f"      • tpCR {ic.tpCR}: R$ {ic.vrCR:.2f}")
            
            print(f"   💰 TOTAL DO PERÍODO: R$ {total_periodo:.2f}")
            print(f"   ✅ Este será o valor usado no cálculo de correção")
    
    print("\n" + "="*70)
    print("✅ TESTE CONCLUÍDO")
    print("="*70 + "\n")

session.close()
