import sqlite3
conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# Check idePeriodo by info_contr_id
print('=== S2500IdePeriodo (info_contr_id=6) ===')
for row in c.execute('SELECT * FROM s2500_ide_periodo WHERE info_contr_id=6'):
    print(row)

# Check if baseCalculo table exists
print()
tables = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%base%'")]
print(f'Tables with base: {tables}')

# Check baseCalculo if it exists
for t in tables:
    print(f'\n=== {t} columns ===')
    for col in c.execute(f'PRAGMA table_info({t})'):
        print(col)
    # Show data for draft 5 if draft_id column exists
    cols = [col[1] for col in c.execute(f'PRAGMA table_info({t})')]
    if 'draft_id' in cols:
        print(f'\n{t} data (draft_id=5):')
        for row in c.execute(f'SELECT * FROM {t} WHERE draft_id=5'):
            print(row)

conn.close()
