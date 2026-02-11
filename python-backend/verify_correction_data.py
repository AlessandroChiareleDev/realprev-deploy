"""
Script para verificar dados de correção automática 100% salvos no banco
"""
import sqlite3
from decimal import Decimal

def verificar_correcao_auto100():
    conn = sqlite3.connect('s2501.db')
    cursor = conn.cursor()
    
    print("=" * 80)
    print("📊 VERIFICAÇÃO: calcAuto100_correc")
    print("=" * 80)
    
    # 1. Registro principal
    cursor.execute("""
        SELECT id, cpf, nr_proc_trab, data_calculo, total_tributos, 
               multa_aplicada, observacoes
        FROM calcAuto100_correc 
        WHERE cpf = '89259378249'
        ORDER BY id DESC
        LIMIT 1
    """)
    
    registro = cursor.fetchone()
    if registro:
        print(f"\n✅ ID: {registro[0]}")
        print(f"   CPF: {registro[1]}")
        print(f"   Processo: {registro[2]}")
        print(f"   Data Cálculo: {registro[3]}")
        print(f"   Total Tributos: R$ {registro[4]}")
        print(f"   Multa Aplicada: {registro[5]}")
        print(f"   Observações: {registro[6]}")
        
        calc_id = registro[0]
        
        print("\n" + "=" * 80)
        print("📋 VERIFICAÇÃO: calcAuto100_correc_detalhes")
        print("=" * 80)
        
        # 2. Detalhes
        cursor.execute("""
            SELECT perRef, tpCR, vrCR_original, vrCR_atualizado,
                   percentual_selic, dias_atraso, valor_juros,
                   valor_multa, multa_aplicada
            FROM calcAuto100_correc_detalhes
            WHERE calc_auto100_correc_id = ?
            ORDER BY perRef, tpCR
        """, (calc_id,))
        
        detalhes = cursor.fetchall()
        print(f"\n📦 Total de detalhes: {len(detalhes)}")
        print("\n" + "-" * 120)
        print(f"{'Período':<12} {'Código':<10} {'Original':<15} {'Atualizado':<15} {'SELIC %':<12} {'Dias':<8} {'Juros':<15} {'Multa':<15}")
        print("-" * 120)
        
        for d in detalhes:
            per_ref = d[0]
            tp_cr = d[1]
            vr_original = float(d[2]) if d[2] else 0.0
            vr_atualizado = float(d[3]) if d[3] else 0.0
            selic = float(d[4]) if d[4] else 0.0
            dias = d[5] or 0
            juros = float(d[6]) if d[6] else 0.0
            multa = float(d[7]) if d[7] else 0.0
            
            # Verificar se atualização está correta
            diferenca = vr_atualizado - vr_original
            esperado = vr_original + juros
            
            status = "✅" if abs(vr_atualizado - esperado) < 0.01 else "❌"
            
            print(f"{per_ref:<12} {tp_cr:<10} R$ {vr_original:>10.2f}  R$ {vr_atualizado:>10.2f}  {selic:>9.4f}%  {dias:>6}  R$ {juros:>10.2f}  R$ {multa:>10.2f}  {status}")
        
        print("-" * 120)
        
        # 3. Análise de problemas
        print("\n" + "=" * 80)
        print("🔍 ANÁLISE DE PROBLEMAS")
        print("=" * 80)
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN vrCR_atualizado = vrCR_original THEN 1 END) as sem_correcao,
                COUNT(CASE WHEN vrCR_atualizado IS NULL THEN 1 END) as nulos,
                SUM(CAST(vrCR_original AS REAL)) as soma_original,
                SUM(CAST(vrCR_atualizado AS REAL)) as soma_atualizada
            FROM calcAuto100_correc_detalhes
            WHERE calc_auto100_correc_id = ?
        """, (calc_id,))
        
        analise = cursor.fetchone()
        print(f"\n📊 Total de registros: {analise[0]}")
        print(f"⚠️  Sem correção (original = atualizado): {analise[1]}")
        print(f"❌ Valores nulos: {analise[2]}")
        print(f"💰 Soma Original: R$ {analise[3]:.2f}")
        print(f"💰 Soma Atualizada: R$ {analise[4]:.2f}")
        print(f"📈 Diferença Total: R$ {(analise[4] - analise[3]):.2f}")
        
    else:
        print("\n❌ Nenhum registro encontrado para CPF 89259378249")
    
    conn.close()

if __name__ == "__main__":
    verificar_correcao_auto100()
