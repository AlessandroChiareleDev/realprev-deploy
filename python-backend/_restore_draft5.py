"""Restore draft 5 DB state for S-2500 retry"""
import sqlite3

conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# 1. Restore indContr=S and matricula in s2500_info_contr (id=6)
c.execute("UPDATE s2500_info_contr SET indContr='S', matricula='0000420MTZPRESID19941004' WHERE id=6")
print(f'info_contr updated: {c.rowcount} rows')

# 2. Restore infoAgNocivo in s2500_ide_periodo (id=107)
c.execute("UPDATE s2500_ide_periodo SET infoAgNocivo='1' WHERE id=107")
print(f'ide_periodo updated: {c.rowcount} rows')

# 3. Reset draft 5 status to 'draft'
c.execute("UPDATE s2500_drafts SET status='draft', xml_gerado=NULL, xml_assinado=NULL, nr_recibo=NULL, protocolo=NULL, xml_retorno=NULL, ocorrencias=NULL, retorno_completo=NULL WHERE id=5")
print(f'draft status reset: {c.rowcount} rows')

conn.commit()

# Verify
c.execute('SELECT indContr, matricula, codCateg FROM s2500_info_contr WHERE id=6')
print(f'Verify info_contr: {c.fetchone()}')
c.execute('SELECT infoAgNocivo FROM s2500_ide_periodo WHERE id=107')
print(f'Verify ide_periodo: {c.fetchone()}')
c.execute('SELECT status FROM s2500_drafts WHERE id=5')
print(f'Verify draft status: {c.fetchone()}')
conn.close()
print('Done!')
