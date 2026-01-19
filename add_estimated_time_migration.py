"""
Migration script to add estimated_time column to tickets table
Run this script once to add the estimated_time field to existing database
"""
import sys
from sqlalchemy import text
from app.infrastructure.database.database import get_db_session
from app.infrastructure.config.settings import settings

def add_estimated_time_column():
    """Add estimated_time column to tickets table"""
    db = next(get_db_session())
    try:
        # Check if column already exists
        if settings.DATABASE_TYPE == "postgresql":
            check_query = text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='tickets' AND column_name='estimated_time'
            """)
        else:
            # SQLite
            check_query = text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='tickets'
            """)
        
        result = db.execute(check_query)
        column_exists = result.fetchone() is not None
        
        if column_exists:
            print("✅ Column 'estimated_time' already exists in tickets table")
            return
        
        # Add the column
        if settings.DATABASE_TYPE == "postgresql":
            alter_query = text("""
                ALTER TABLE tickets 
                ADD COLUMN estimated_time VARCHAR(100)
            """)
        else:
            # SQLite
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
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Running migration to add estimated_time column...")
    add_estimated_time_column()
    print("✅ Migration completed!")



