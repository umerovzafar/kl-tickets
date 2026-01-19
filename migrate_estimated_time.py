"""
Migration script to add estimated_time column to tickets table
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.infrastructure.database.base import SessionLocal

def add_estimated_time_column():
    """Add estimated_time column to tickets table"""
    db = SessionLocal()
    try:
        # Check if column already exists (PostgreSQL)
        check_query = text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='tickets' AND column_name='estimated_time'
        """)
        
        result = db.execute(check_query)
        column_exists = result.fetchone() is not None
        
        if column_exists:
            print("✅ Column 'estimated_time' already exists in tickets table")
            return
        
        # Add the column
        alter_query = text("""
            ALTER TABLE tickets 
            ADD COLUMN estimated_time VARCHAR(100)
        """)
        
        db.execute(alter_query)
        db.commit()
        print("✅ Successfully added 'estimated_time' column to tickets table")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error adding column: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Running migration to add estimated_time column...")
    try:
        add_estimated_time_column()
        print("✅ Migration completed!")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)

