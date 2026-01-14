"""
Migration script to add description column to user_logs table
"""
import sqlite3
import os

# Path to the database
DB_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")

def migrate():
    print(f"Connecting to database: {DB_PATH}")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if the column already exists
        cursor.execute("PRAGMA table_info(user_logs)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'description' in columns:
            print("Column 'description' already exists in user_logs table. No migration needed.")
            conn.close()
            return
        
        # Add the description column
        print("Adding 'description' column to user_logs table...")
        cursor.execute("ALTER TABLE user_logs ADD COLUMN description TEXT")
        
        # Update existing records with a default description based on action
        print("Updating existing records with default descriptions...")
        cursor.execute("""
            UPDATE user_logs 
            SET description = 
                CASE 
                    WHEN action = 'login' THEN 'Login realizado'
                    ELSE 'Ação: ' || action
                END
        """)
        
        conn.commit()
        print(f"Migration completed successfully. {cursor.rowcount} rows updated.")
        
        # Verify the change
        cursor.execute("PRAGMA table_info(user_logs)")
        columns = cursor.fetchall()
        print("\nCurrent table structure:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        conn.close()
        print("\nDatabase connection closed.")
        
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        if conn:
            conn.rollback()
            conn.close()
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        if conn:
            conn.rollback()
            conn.close()
        raise

if __name__ == "__main__":
    migrate()
