"""
Script to add has_installment, installment_type, num_installments and manual_entry_mode fields to ide_trabs table
"""
from database import engine
from sqlalchemy import text

def add_columns():
    with engine.connect() as conn:
        try:
            # Add has_installment column
            conn.execute(text("ALTER TABLE ide_trabs ADD COLUMN has_installment BOOLEAN DEFAULT 0"))
            print("✓ Added has_installment column")
        except Exception as e:
            print(f"has_installment column might already exist: {e}")
        
        try:
            # Add installment_type column
            conn.execute(text("ALTER TABLE ide_trabs ADD COLUMN installment_type TEXT"))
            print("✓ Added installment_type column")
        except Exception as e:
            print(f"installment_type column might already exist: {e}")
        
        try:
            # Add num_installments column
            conn.execute(text("ALTER TABLE ide_trabs ADD COLUMN num_installments INTEGER"))
            print("✓ Added num_installments column")
        except Exception as e:
            print(f"num_installments column might already exist: {e}")
        
        try:
            # Add manual_entry_mode column
            conn.execute(text("ALTER TABLE ide_trabs ADD COLUMN manual_entry_mode TEXT"))
            print("✓ Added manual_entry_mode column")
        except Exception as e:
            print(f"manual_entry_mode column might already exist: {e}")
        
        conn.commit()
        print("\n✓ Migration completed successfully!")

if __name__ == "__main__":
    add_columns()
