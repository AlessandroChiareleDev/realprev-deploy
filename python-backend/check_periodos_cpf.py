"""
Script para verificar períodos de CalcTrib para um CPF específico
"""
import sqlite3
from datetime import datetime

# Conectar ao banco
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# CPF a verificar (sem formatação)
cpf_busca = '53268070841'

print(f"\n🔍 Buscando dados para CPF: {cpf_busca}\n")

# Buscar IdeTrab
cursor.execute("""
    SELECT id, cpfTrab
    FROM ide_trabs
    WHERE cpfTrab = ?
""", (cpf_busca,))

ide_trab_rows = cursor.fetchall()

if not ide_trab_rows:
    print(f"❌ Nenhum IdeTrab encontrado para CPF {cpf_busca}")
else:
    for row in ide_trab_rows:
        ide_trab_id = row[0]
        cpf = row[1]
        print(f"✅ IdeTrab encontrado:")
        print(f"   ID: {ide_trab_id}")
        print(f"   CPF: {cpf}")
        print()
        
        # Buscar CalcTrib associados
        cursor.execute("""
            SELECT id, perRef, vrBcCpMensal, vrinss
            FROM calc_tribs
            WHERE ide_trab_id = ?
            ORDER BY perRef
        """, (ide_trab_id,))
        
        calc_trib_rows = cursor.fetchall()
        
        if not calc_trib_rows:
            print(f"   ⚠️  Nenhum CalcTrib encontrado")
        else:
            print(f"   📊 CalcTrib encontrados ({len(calc_trib_rows)} períodos):")
            print()
            for calc_id, per_ref, vr_bc, vr_inss in calc_trib_rows:
                print(f"      • {per_ref}: R$ {vr_bc:.2f} (INSS: R$ {vr_inss:.2f}) [ID: {calc_id}]")
            
            # Verificar primeiro e último período
            primeiro_periodo = calc_trib_rows[0][1]
            ultimo_periodo = calc_trib_rows[-1][1]
            print()
            print(f"   📅 Primeiro período: {primeiro_periodo}")
            print(f"   📅 Último período: {ultimo_periodo}")
            print()

conn.close()
