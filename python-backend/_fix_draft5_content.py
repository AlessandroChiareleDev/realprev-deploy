import sqlite3
conn = sqlite3.connect('s2501.db')
c = conn.cursor()

# 1. indContr S -> N (sem vinculo previo no eSocial)
c.execute("UPDATE s2500_info_contr SET indContr='N', matricula=NULL WHERE id=6 AND draft_id=5")
print(f"Updated s2500_info_contr: {c.rowcount} row(s) - indContr=N, matricula=NULL")

# Verify
for row in c.execute("SELECT id, draft_id, tpContr, indContr, matricula FROM s2500_info_contr WHERE id=6"):
    print(f"  After: {row}")

# 2. infoAgNocivo -> NULL
c.execute("UPDATE s2500_ide_periodo SET infoAgNocivo=NULL WHERE id=107 AND draft_id=5")
print(f"\nUpdated s2500_ide_periodo: {c.rowcount} row(s) - infoAgNocivo=NULL")

for row in c.execute("SELECT id, perRef, infoAgNocivo FROM s2500_ide_periodo WHERE id=107"):
    print(f"  After: {row}")

# 3. Reset draft status
c.execute("UPDATE s2500_drafts SET status='draft', xml_path=NULL WHERE id=5")
print(f"\nDraft 5 reset to draft")

conn.commit()
conn.close()
print("\nAll fixes applied!")
