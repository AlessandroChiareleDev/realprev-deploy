"""
Script para testar ordenação cronológica e exibição de competência/código
"""
from database import SessionLocal
from models import CalcAuto100Correc, CalcAuto100CorrecDetalhe, EvtContProc
from sqlalchemy import func

session = SessionLocal()

print("\n" + "="*80)
print("🧪 TESTE DE ORDENAÇÃO CRONOLÓGICA E CLASSIFICAÇÃO")
print("="*80)

# Buscar primeiro cálculo auto100
calc_auto100 = session.query(CalcAuto100Correc).first()

if not calc_auto100:
    print("\n❌ Nenhum CalcAuto100Correc encontrado no banco")
else:
    print(f"\n✅ CalcAuto100Correc ID: {calc_auto100.id}")
    print(f"   CPF: {calc_auto100.cpf}")
    print(f"   Processo ID: {calc_auto100.evt_cont_proc_id}")
    
    # Buscar detalhes COM ordenação cronológica
    print("\n" + "-"*80)
    print("📊 DETALHES ORDENADOS CRONOLOGICAMENTE:")
    print("-"*80)
    
    detalhes = session.query(CalcAuto100CorrecDetalhe).filter(
        CalcAuto100CorrecDetalhe.calc_auto100_correc_id == calc_auto100.id
    ).order_by(
        # Ordenação cronológica: converter MM/YYYY para YYYY-MM
        func.substr(CalcAuto100CorrecDetalhe.perRef, 4, 4) + '-' + func.substr(CalcAuto100CorrecDetalhe.perRef, 1, 2)
    ).all()
    
    print(f"\n   Total de períodos: {len(detalhes)}")
    print()
    
    for i, det in enumerate(detalhes, 1):
        print(f"   {i}. Competência: {det.perRef}")
        print(f"      Tipo Contribuição: {det.tipo_contribuicao}")
        print(f"      Código Receita: {det.codigo_receita}")
        print(f"      Valor Original: R$ {det.vrCR_original:.2f}")
        print(f"      Juros SELIC: R$ {det.valor_juros:.2f} ({det.percentual_selic:.2f}%)")
        print(f"      Total Atualizado: R$ {det.vrCR_atualizado:.2f}")
        print()
    
    # Verificar ordenação
    periodos = [det.perRef for det in detalhes]
    print("-"*80)
    print("🔍 VERIFICAÇÃO DE ORDENAÇÃO:")
    print("-"*80)
    print(f"   Períodos na ordem retornada: {' → '.join(periodos)}")
    
    # Converter para formato comparável
    def periodo_para_data(per_ref):
        mes, ano = per_ref.split('/')
        return f"{ano}-{mes}"
    
    periodos_ordenados = sorted(periodos, key=periodo_para_data)
    
    if periodos == periodos_ordenados:
        print("   ✅ ORDENAÇÃO CRONOLÓGICA CORRETA!")
    else:
        print("   ❌ ORDENAÇÃO INCORRETA!")
        print(f"   Deveria ser: {' → '.join(periodos_ordenados)}")

print("\n" + "="*80)
print("✅ TESTE CONCLUÍDO")
print("="*80 + "\n")

session.close()
