"""Quick fix script to add estimated_time column"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from sqlalchemy import text
    from app.infrastructure.database.base import SessionLocal
    
    print("🔄 Connecting to database...")
    db = SessionLocal()
    
    try:
        # Check if column exists
        print("🔍 Checking if column exists...")
        check_result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'tickets' AND column_name = 'estimated_time'
        """))
        
        if check_result.fetchone():
            print("✅ Column 'estimated_time' already exists!")
        else:
            print("➕ Adding column 'estimated_time'...")
            db.execute(text("ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100)"))
            db.commit()
            print("✅ Column 'estimated_time' added successfully!")
            
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()
        print("✅ Database connection closed")
        
except Exception as e:
    print(f"❌ Failed to import or connect: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("✅ Migration completed successfully!")



