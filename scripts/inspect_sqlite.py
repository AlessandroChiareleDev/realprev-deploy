"""Inspect the SQLite s2501.db from Lobo's repo"""
import sqlite3
import os

DB_PATH = r"C:\Users\xandao\Documents\GitHub\Projeto-Lobo\python-backend\s2501.db"

if not os.path.exists(DB_PATH):
    print(f"ERROR: {DB_PATH} not found")
    exit(1)

print(f"File size: {os.path.getsize(DB_PATH):,} bytes")
print(f"File: {DB_PATH}")
print("=" * 60)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# List all tables
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [t[0] for t in cur.fetchall()]
print(f"\nTables ({len(tables)}):")
print("-" * 40)

for table in tables:
    cur.execute(f"SELECT COUNT(*) FROM [{table}]")
    count = cur.fetchone()[0]
    
    # Get columns
    cur.execute(f"PRAGMA table_info([{table}])")
    cols = cur.fetchall()
    col_names = [c[1] for c in cols]
    
    print(f"\n  {table}: {count} rows")
    print(f"    Columns: {', '.join(col_names)}")
    
    # Show sample data (first 3 rows)
    if count > 0:
        cur.execute(f"SELECT * FROM [{table}] LIMIT 3")
        rows = cur.fetchall()
        for i, row in enumerate(rows):
            print(f"    Row {i+1}: {row}")

conn.close()
print("\n" + "=" * 60)
print("Done.")
