import sqlite3

# Connect to database
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables in database:")
for table in tables:
    print(f"  - {table[0]}")

# Add codSusp column if it doesn't exist
try:
    cursor.execute("ALTER TABLE info_proc_rets ADD COLUMN codSusp VARCHAR(255)")
    conn.commit()
    print("\n✓ Column codSusp added successfully!")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("\n✓ Column codSusp already exists!")
    elif "no such table" in str(e).lower():
        print("\n✗ Table info_proc_rets not found! Available tables listed above.")
    else:
        print(f"\n✗ Error: {e}")

conn.close()
