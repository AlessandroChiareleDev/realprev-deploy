"""
Teste rápido para verificar se a busca FPAS 787 está correta
"""
import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

print("\n" + "="*80)
print("TESTE: Busca FPAS 787 com coop='N'")
print("="*80)

cursor.execute('''
    SELECT codfpas, coop, ccp, agro, tipo_contribuicao, percentual, cod_receita 
    FROM fpas 
    WHERE codfpas = "787" 
      AND coop = "N"
    ORDER BY tipo_contribuicao
''')

rows = cursor.fetchall()

if rows:
    print(f"\n✅ {len(rows)} contribuições encontradas:\n")
    print(f"{'Tipo Contribuição':25} | {'Percentual':10} | {'Código Receita':15}")
    print("-" * 60)
    
    total_percentual = 0
    for r in rows:
        print(f"{r[4]:25} | {r[5]:10.2f}% | {r[6]:15}")
        total_percentual += r[5]
    
    print("-" * 60)
    print(f"{'TOTAL':25} | {total_percentual:10.2f}% |")
    
    print("\n📋 CONTRIBUIÇÕES ESPERADAS:")
    print("   • Prev. Social: 20.00% (113851)")
    print("   • Salário-Educação: 2.50% (117051)")
    print("   • INCRA: 0.20% (117651)")
    print("   • SENAR: 2.50% (121353)")
    print("   TOTAL: 25.20%")
    
    if total_percentual == 25.20:
        print("\n✅ TESTE PASSOU! Total correto: 25.20%")
    else:
        print(f"\n⚠️ ATENÇÃO! Total esperado: 25.20%, obtido: {total_percentual}%")
else:
    print("\n❌ ERRO: Nenhuma contribuição encontrada!")

conn.close()
