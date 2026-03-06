"""Auditoria rápida: S-2500 vs S-2501 no banco"""
import sqlite3

conn = sqlite3.connect('s2501.db')
cur = conn.cursor()

# 1. S2500_DRAFTS — form_data ainda tem conteúdo?
print("=" * 60)
print("S2500_DRAFTS — coluna form_data")
print("=" * 60)
cur.execute("SELECT id, length(form_data), status FROM s2500_drafts ORDER BY id")
for r in cur.fetchall():
    blob_len = r[1] or 0
    has_blob = "JSON BLOB!" if blob_len > 10 else "vazio/nulo"
    print(f"  Draft #{r[0]}: form_data={blob_len} chars ({has_blob}), status={r[2]}")

# 2. Tabelas normalizadas S-2500
print("\n" + "=" * 60)
print("TABELAS NORMALIZADAS S-2500")
print("=" * 60)
for t in ['s2500_ide_evento','s2500_ide_empregador','s2500_info_processo','s2500_ide_trab','s2500_info_contr','s2500_ide_estab','s2500_ide_periodo','s2500_remuneracao']:
    cur.execute(f"SELECT COUNT(*) FROM [{t}]")
    print(f"  {t}: {cur.fetchone()[0]} rows")

# 3. Tabelas S-2501 para comparação
print("\n" + "=" * 60)
print("TABELAS S-2501 (para comparação)")
print("=" * 60)
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%s2501%' ORDER BY name")
tables = [r[0] for r in cur.fetchall()]
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM [{t}]")
    print(f"  {t}: {cur.fetchone()[0]} rows")

# 4. S-2501 usa drafts/form_data?
print("\n" + "=" * 60)
print("S-2501 tem blob form_data?")
print("=" * 60)
# Check the evt_cont_proc repo table
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('s2501_repo','evt_cont_proc_repo','esocial_eventos_repo')")
repos = [r[0] for r in cur.fetchall()]
print(f"  Tabelas repo S-2501: {repos}")

# Check S-2501 modelo principal
cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='ide_trab'")
schema = cur.fetchone()
if schema:
    has_form_data = "form_data" in schema[0].lower()
    print(f"  ide_trab tem form_data? {has_form_data}")
    
# Check evtContProc repo
cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='evt_cont_proc_repo'")
schema = cur.fetchone()
if schema:
    has_form_data = "form_data" in schema[0].lower()
    print(f"  evt_cont_proc_repo tem form_data? {has_form_data}")
    print(f"  Schema: {schema[0][:200]}...")

# 5. Todas as tabelas do banco com contagem
print("\n" + "=" * 60)
print("TODAS AS TABELAS DO BANCO")
print("=" * 60)
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
all_tables = [r[0] for r in cur.fetchall()]
print(f"  Total: {len(all_tables)} tabelas\n")
s2501_tables = []
s2500_tables = []
other_tables = []
for t in all_tables:
    cur.execute(f"SELECT COUNT(*) FROM [{t}]")
    cnt = cur.fetchone()[0]
    if 's2500' in t:
        s2500_tables.append((t, cnt))
    elif t in ('ide_trab','ide_empregador','evt_cont_proc','ide_proc','calc_trib',
               'info_cr_contribs','info_cr_irrf','info_ir_complem','info_dep',
               'ded_depen','pen_alim','calcauto100_correc','calcauto100_correc_detalhes',
               'info_cr_fgts'):
        s2501_tables.append((t, cnt))
    else:
        other_tables.append((t, cnt))

print("  --- S-2500 ---")
for t, cnt in s2500_tables:
    print(f"    {t}: {cnt}")
print("\n  --- S-2501 (tabelas normalizadas) ---")
for t, cnt in s2501_tables:
    print(f"    {t}: {cnt}")
print("\n  --- Outras ---")
for t, cnt in other_tables:
    marker = " <<<" if cnt > 0 else ""
    print(f"    {t}: {cnt}{marker}")

conn.close()
print("\n✅ Auditoria concluída")
