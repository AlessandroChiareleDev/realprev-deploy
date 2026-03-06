"""
Migração: Limpar JSON blob (form_data) dos drafts S-2500 existentes.
Os dados já estão nas tabelas normalizadas — o blob não é mais lido.

Uso: python _clear_s2500_blob_data.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Verificar estado atual
    cursor.execute("SELECT id, LENGTH(form_data) as blob_len FROM s2500_drafts WHERE form_data IS NOT NULL AND form_data != '{}'")
    rows = cursor.fetchall()
    
    if not rows:
        print("✅ Nenhum blob para limpar — todos os drafts já estão limpos.")
        conn.close()
        return
    
    print(f"📋 {len(rows)} drafts com blob data:")
    for row in rows:
        print(f"   Draft #{row[0]}: {row[1]} chars")
    
    # Verificar que os dados normalizados existem antes de limpar
    for row in rows:
        draft_id = row[0]
        cursor.execute("SELECT COUNT(*) FROM s2500_ide_evento WHERE draft_id = ?", (draft_id,))
        ide_count = cursor.fetchone()[0]
        if ide_count == 0:
            print(f"   ⚠️ Draft #{draft_id}: SEM dados normalizados em s2500_ide_evento — PULANDO")
            continue
    
    # Limpar blob data (setar para '{}' — SQLite NOT NULL constraint impede NULL)
    cursor.execute("UPDATE s2500_drafts SET form_data = '{}' WHERE LENGTH(form_data) > 2")
    affected = cursor.rowcount
    conn.commit()
    
    print(f"\n✅ {affected} drafts limpos (form_data → '{{}}')")
    
    # Verificar resultado
    cursor.execute("SELECT id, LENGTH(form_data) as blob_len FROM s2500_drafts")
    for row in cursor.fetchall():
        status = "CLEAN ✅" if row[1] <= 2 else f"STILL {row[1]} chars ❌"
        print(f"   Draft #{row[0]}: {status}")
    
    conn.close()

if __name__ == "__main__":
    main()
