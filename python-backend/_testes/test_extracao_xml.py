"""
Teste de extração de dados do XML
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

print("="*60)
print("TESTE DE EXTRAÇÃO DE DADOS DO XML")
print("="*60)
print(f"\nArquivo: {xml_path}")
print(f"Existe: {os.path.exists(xml_path)}")

dados = extrair_dados_xml(xml_path)

if dados:
    print("\n✅ Extração bem-sucedida!")
    print(f"\nContribuições: {len(dados.get('contribuicoes', {}))} períodos")
    print(f"IRRF: {len(dados.get('irrf', {}))} registros")
    print(f"Bases de cálculo: {len(dados.get('bases_calculo', {}))} períodos")
    
    if dados.get('contribuicoes'):
        print(f"\nPrimeiro período: {list(dados['contribuicoes'].keys())[0] if dados['contribuicoes'] else 'N/A'}")
        primeiro_periodo = list(dados['contribuicoes'].values())[0] if dados['contribuicoes'] else {}
        print(f"CRs no primeiro período: {len(primeiro_periodo)}")
else:
    print("\n❌ Falha na extração!")
    print("Verifique o namespace e a estrutura do XML")
