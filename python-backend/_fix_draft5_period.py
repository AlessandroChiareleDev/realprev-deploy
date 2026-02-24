"""Fix draft 5 period from 2017-10 to 2018-01 and reset status"""
import sqlite3, json

conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# 1. Atualizar perRef na tabela ide_periodo
c.execute("UPDATE s2500_ide_periodo SET perRef='2018-01' WHERE id=107 AND draft_id=5")
print(f'ide_periodo atualizado: {c.rowcount} registro(s)')

# 2. Atualizar form_data do draft
c.execute('SELECT form_data FROM s2500_drafts WHERE id=5')
fd = json.loads(c.fetchone()[0])

# Verificar infoContr.periodos
ic = fd.get('infoContr', {})
if 'periodos' in ic:
    for p in ic.get('periodos', []):
        if p.get('perRef') == '2017-10':
            p['perRef'] = '2018-01'
            print('  form_data.infoContr.periodos atualizado')

# Verificar infoBaseTrib.periodos
ibt = fd.get('infoBaseTrib', {})
if 'periodos' in ibt:
    for p in ibt.get('periodos', []):
        if p.get('perRef') == '2017-10':
            p['perRef'] = '2018-01'
            print('  form_data.infoBaseTrib.periodos atualizado')

# Reset status para draft
c.execute('UPDATE s2500_drafts SET form_data=?, status=? WHERE id=5',
          (json.dumps(fd, ensure_ascii=False), 'draft'))
print(f'draft status resetado para draft: {c.rowcount}')

conn.commit()

# Verificar
c.execute('SELECT perRef FROM s2500_ide_periodo WHERE draft_id=5')
print(f'Periodo confirmado: {c.fetchone()[0]}')
c.execute('SELECT status FROM s2500_drafts WHERE id=5')
print(f'Status draft: {c.fetchone()[0]}')

conn.close()
print('OK - pronto para reenvio!')
