"""Check draft 5 details and S-1000 period match"""
import sqlite3, json

conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# Draft 5 - APPA
c.execute('SELECT id, nr_insc, cpf_trab, nm_trab, nr_proc_trab, status, protocolo, ocorrencias, form_data FROM s2500_drafts WHERE id=5')
r = c.fetchone()
print(f'Draft ID: {r[0]}')
print(f'CNPJ: {r[1]}')
print(f'CPF: {r[2]}')
print(f'Nome: {r[3]}')
print(f'Processo: {r[4]}')
print(f'Status: {r[5]}')
print(f'Protocolo: {r[6]}')
print(f'Ocorrencias: {r[7]}')

# Verificar form_data para ver os periodos
fd = json.loads(r[8]) if r[8] else {}
print(f'\n=== FORM_DATA (chaves) ===')
for k in sorted(fd.keys()):
    val = fd[k]
    if isinstance(val, (list, dict)):
        print(f'  {k}: {json.dumps(val, ensure_ascii=False)[:200]}')
    else:
        print(f'  {k}: {val}')

# Verificar dtSentenca e periodos
print(f'\ndtSentenca: {fd.get("dtSentenca", "N/A")}')
print(f'periodos: {json.dumps(fd.get("periodos", []), ensure_ascii=False)[:500]}')

# Verificar ide_periodo da S-2500
print(f'\n=== S2500_IDE_PERIODO (draft 5) ===')
c.execute('SELECT * FROM s2500_ide_periodo WHERE draft_id=5')
cols = [desc[0] for desc in c.description]
print(f'Colunas: {cols}')
for row in c.fetchall():
    print(f'  {row}')

# Verificar S-2500 ide_evento para ver tpAmb
print(f'\n=== S2500_IDE_EVENTO (draft 5) ===')
c.execute('SELECT * FROM s2500_ide_evento WHERE draft_id=5')
cols = [desc[0] for desc in c.description]
print(f'Colunas: {cols}')
for row in c.fetchall():
    print(f'  {row}')

# Verificar S-2500 info_processo
print(f'\n=== S2500_INFO_PROCESSO (draft 5) ===')
c.execute('SELECT * FROM s2500_info_processo WHERE draft_id=5')
cols = [desc[0] for desc in c.description]
print(f'Colunas: {cols}')
for row in c.fetchall():
    print(f'  {row}')

conn.close()
