"""Reset draft 5 and resend"""
import sqlite3
conn = sqlite3.connect('s2501.db')
conn.execute("UPDATE s2500_drafts SET status='draft', protocolo=NULL, ocorrencias=NULL, xml_gerado=NULL, xml_assinado=NULL, xml_path=NULL, xml_raw_path=NULL WHERE id=5")
conn.commit()
conn.close()
print('Draft 5 resetado para draft')
