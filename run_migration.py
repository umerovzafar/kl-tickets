"""Run migration to add estimated_time column"""
import asyncio
from sqlalchemy import text
from app.infrastructure.database.database import get_db_session

async def run_migration():
    """Add estimated_time column to tickets table"""
    db = next(get_db_session())
    try:
        # Check if column exists
        check_query = text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'tickets' AND column_name = 'estimated_time'
        """)
        
        result = db.execute(check_query)
        if result.fetchone():
            print("✅ Column 'estimated_time' already exists")
            return
        
        # Add column
        alter_query = text("""
            ALTER TABLE tickets 
            ADD COLUMN estimated_time VARCHAR(100)
        """)
        
        db.execute(alter_query)
        db.commit()
        print("✅ Successfully added 'estimated_time' column")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Running migration...")
    run_migration()
    print("✅ Done!")



