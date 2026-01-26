import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

print("\n" + "="*80)
print("FPAS 787 - Verificação de Registros")
print("="*80)

cursor.execute('''
    SELECT codfpas, coop, ccp, agro, tipo_contribuicao, percentual, cod_receita 
    FROM fpas 
    WHERE codfpas = "787" 
    ORDER BY tipo_contribuicao
''')

rows = cursor.fetchall()

if rows:
    print(f"\n✅ {len(rows)} registros encontrados:\n")
    print(f"{'FPAS':6} | {'Coop':4} | {'CCP':3} | {'Agro':4} | {'Tipo Contribuição':25} | {'%':6} | {'Receita':7}")
    print("-" * 90)
    for r in rows:
        print(f"{r[0]:6} | {r[1]:4} | {r[2]:3} | {r[3]:4} | {r[4]:25} | {r[5]:6.2f} | {r[6]:7}")
else:
    print("\n❌ NENHUM registro encontrado para FPAS 787!")

print("\n" + "="*80)
print("Critérios da consulta do código:")
print("   codfpas=787, coop='N', ccp='S', agro='N'")
print("="*80)

cursor.execute('''
    SELECT codfpas, coop, ccp, agro, tipo_contribuicao, percentual, cod_receita 
    FROM fpas 
    WHERE codfpas = "787" 
      AND coop = "N"
      AND ccp = "S"
      AND agro = "N"
    ORDER BY tipo_contribuicao
''')

rows2 = cursor.fetchall()

if rows2:
    print(f"\n✅ {len(rows2)} registros encontrados com critérios exatos:\n")
    print(f"{'FPAS':6} | {'Coop':4} | {'CCP':3} | {'Agro':4} | {'Tipo Contribuição':25} | {'%':6} | {'Receita':7}")
    print("-" * 90)
    for r in rows2:
        print(f"{r[0]:6} | {r[1]:4} | {r[2]:3} | {r[3]:4} | {r[4]:25} | {r[5]:6.2f} | {r[6]:7}")
else:
    print("\n❌ NENHUM registro com critérios exatos!")
    print("\n💡 SUGESTÃO: Verificar se os critérios no banco estão como NULL ou diferentes")

conn.close()
