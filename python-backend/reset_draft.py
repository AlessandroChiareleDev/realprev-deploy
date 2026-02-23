import sqlite3
conn = sqlite3.connect('s2501.db')
c = conn.cursor()
c.execute("""UPDATE s2500_drafts SET 
    status='draft', 
    ocorrencias=NULL, 
    send_error=NULL, 
    error_message=NULL, 
    error_at=NULL, 
    consulta_status=NULL, 
    consulta_codigo=NULL, 
    consulta_descricao=NULL, 
    consulta_at=NULL, 
    consulta_erro=NULL, 
    protocolo=NULL, 
    nr_recibo=NULL, 
    xml_path=NULL, 
    xml_raw_path=NULL, 
    signed_at=NULL, 
    signed_by=NULL, 
    sent_at=NULL, 
    sent_by=NULL 
WHERE cpf_trab=?""", ('17610623873',))
conn.commit()
print(f'Reset draft - rows: {c.rowcount}')
conn.close()
