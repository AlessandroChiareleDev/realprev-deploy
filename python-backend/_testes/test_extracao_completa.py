"""
Teste completo de detecção das 3 alterações
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from esocial.comparador_dados import extrair_dados_xml

xml_path = os.path.join(
    os.path.dirname(__file__),
    "Repositorio_XML",
    "S2501_80804799253_0000389-04.2025.5.08.0117_RETIF_20260105_173424.xml"
)

print("="*70)
print("TESTE DE EXTRAÇÃO COMPLETA - VERIFICAR InfoIR")
print("="*70)

dados = extrair_dados_xml(xml_path)

if dados:
    print("\n✅ Dados extraídos com sucesso!")
    
    print(f"\n📊 Resumo:")
    print(f"  Contribuições: {len(dados.get('contribuicoes', {}))} períodos")
    print(f"  IRRF: {len(dados.get('irrf', {}))} registros")
    print(f"  Bases de cálculo: {len(dados.get('bases_calculo', {}))} períodos")
    print(f"  InfoIR: {'Sim' if dados.get('info_ir') else 'Não'}")
    print(f"  InfoRRA: {'Sim' if dados.get('info_rra') else 'Não'}")
    
    # Verificar InfoIR
    if dados.get('info_ir'):
        print(f"\n💰 InfoIR:")
        info_ir = dados['info_ir']
        for campo, valor in info_ir.items():
            if float(valor) > 0:
                print(f"  {campo}: {valor}")
        
        # Verificar especificamente vrPrevOficial13
        vr_prev_13 = info_ir.get('vrPrevOficial13', '0.00')
        print(f"\n🎯 Previdência Oficial 13º: {vr_prev_13}")
        print(f"   Esperado no teste: 40.73 (antes da alteração)")
        print(f"   Usuário alterou para: 40.75")
    
    # Verificar IRRF
    if dados.get('irrf'):
        print(f"\n💵 IRRF:")
        for tpcr, vrcr in dados['irrf'].items():
            print(f"  CR {tpcr}: {vrcr}")
        
        vr_irrf = dados['irrf'].get('188951', '0.00')
        print(f"\n🎯 Valor do IR (CR 188951): {vr_irrf}")
        print(f"   Esperado no teste: 0.00 (antes da alteração)")
        print(f"   Usuário alterou para: 20.00")
    
    # Verificar contribuição período 2024-07
    if '2024-07' in dados.get('contribuicoes', {}):
        contrib_2024_07 = dados['contribuicoes']['2024-07']
        vr_108251 = contrib_2024_07.get('108251', '0.00')
        print(f"\n🎯 Contribuição 2024-07 CR 108251: {vr_108251}")
        print(f"   Esperado no teste: 32.34 (antes da alteração)")
        print(f"   Usuário alterou para: 32.35")

else:
    print("\n❌ Falha na extração!")
