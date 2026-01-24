#!/usr/bin/env python3
import sqlite3

try:
    conn = sqlite3.connect('/app/s2501_backup_41cf0bd.db')
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('TABELAS NO BACKUP:')
    for t in cur.fetchall():
        try:
            cur.execute(f"SELECT COUNT(*) FROM [{t[0]}]")
            count = cur.fetchone()[0]
            if count > 0:
                print(f"  {t[0]}: {count}")
        except:
            pass
    conn.close()
except Exception as e:
    print(f"Erro: {e}")
