import sqlite3

conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# Verificar registros repos_web_service com protocolo
print("=" * 120)
print("REGISTROS REPOS_WEB_SERVICE COM PROTOCOLO (últimos 10)")
print("=" * 120)
cursor.execute('''
    SELECT id, cpfTrab, processo, protocolo, dtenvio, status 
    FROM repos_web_service 
    WHERE protocolo IS NOT NULL AND protocolo != ''
    ORDER BY id DESC 
    LIMIT 10
''')
repos_rows = cursor.fetchall()
if repos_rows:
    print(f"{'ID':<5} | {'CPF':<15} | {'Processo':<25} | {'Protocolo':<45} | {'Dt Envio':<12} | {'Status':<6}")
    print("-" * 120)
    for r in repos_rows:
        print(f"{r[0]:<5} | {r[1]:<15} | {r[2]:<25} | {r[3]:<45} | {r[4] or 'N/A':<12} | {r[5]:<6}")
else:
    print("❌ Nenhum registro com protocolo encontrado")

# Verificar último registro de retorno S-5501 detalhado
print("\n" + "=" * 120)
print("DETALHES DO ÚLTIMO RETORNO S-5501 (ID 6 - VALORES ZERADOS)")
print("=" * 120)
cursor.execute('''
    SELECT * FROM retorno_s5501 WHERE id = 6
''')
row = cursor.fetchone()
if row:
    cursor.execute('PRAGMA table_info(retorno_s5501)')
    columns = [col[1] for col in cursor.fetchall()]
    print("Campos e valores:")
    for i, col in enumerate(columns):
        print(f"  {col}: {row[i]}")
        
    # Verificar se há tributos/contrib/irrf relacionados
    print("\n  Verificando dados relacionados:")
    cursor.execute('SELECT COUNT(*) FROM retorno_s5501_tributos WHERE retorno_id = 6')
    trib_count = cursor.fetchone()[0]
    print(f"    - Tributos: {trib_count} registros")
    
    cursor.execute('SELECT COUNT(*) FROM retorno_s5501_contrib WHERE tributo_id IN (SELECT id FROM retorno_s5501_tributos WHERE retorno_id = 6)')
    contrib_count = cursor.fetchone()[0]
    print(f"    - Contribuições: {contrib_count} registros")
    
    cursor.execute('SELECT COUNT(*) FROM retorno_s5501_irrf WHERE tributo_id IN (SELECT id FROM retorno_s5501_tributos WHERE retorno_id = 6)')
    irrf_count = cursor.fetchone()[0]
    print(f"    - IRRF: {irrf_count} registros")

# Verificar qual registro foi usado para baixar o S-5501
print("\n" + "=" * 120)
print("VERIFICANDO QUAL REGISTRO FOI USADO PARA BAIXAR")
print("=" * 120)
cursor.execute('''
    SELECT id, cpfTrab, processo, protocolo, nrorecibo, status, dtenvio
    FROM repos_web_service
    WHERE status = 'S'
    ORDER BY id DESC
    LIMIT 5
''')
recent_success = cursor.fetchall()
if recent_success:
    print(f"{'ID':<5} | {'CPF':<15} | {'Processo':<25} | {'Protocolo/Recibo':<45} | {'Status':<6} | {'Dt Envio':<12}")
    print("-" * 120)
    for r in recent_success:
        proto_or_recibo = r[3] if r[3] else r[4]
        print(f"{r[0]:<5} | {r[1]:<15} | {r[2]:<25} | {proto_or_recibo or 'N/A':<45} | {r[5]:<6} | {r[6] or 'N/A':<12}")

conn.close()
print("\n✅ Verificação concluída")
