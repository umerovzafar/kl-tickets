"""Script to check database connection and tables"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.infrastructure.database.base import engine, SessionLocal
from app.infrastructure.database.models import TicketModel, CommentModel, UserModel
from sqlalchemy import inspect, text

def check_database():
    """Check database connection and tables"""
    print("=" * 60)
    print("🔍 Database Diagnostic Tool")
    print("=" * 60)
    
    # Test connection
    print("\n1. Testing database connection...")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ Database connection successful!")
            print(f"   PostgreSQL version: {version}")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
    
    # Check if database exists
    print("\n2. Checking database...")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT current_database()"))
            db_name = result.fetchone()[0]
            print(f"✅ Connected to database: {db_name}")
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False
    
    # Check tables
    print("\n3. Checking tables...")
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"✅ Found {len(tables)} table(s):")
        for table in tables:
            print(f"   - {table}")
        
        # Check if tickets table exists
        if 'tickets' not in tables:
            print("\n⚠️ WARNING: 'tickets' table not found!")
            print("   Run: python -m app.infrastructure.database.init_db")
            return False
        
        # Check tickets table structure
        print("\n4. Checking 'tickets' table structure...")
        columns = inspector.get_columns('tickets')
        print(f"✅ Found {len(columns)} column(s) in 'tickets' table:")
        for col in columns:
            print(f"   - {col['name']}: {col['type']}")
        
        # Check if estimated_time column exists
        column_names = [col['name'] for col in columns]
        if 'estimated_time' not in column_names:
            print("\n⚠️ WARNING: 'estimated_time' column not found!")
            print("   Run: ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100);")
        
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Check data
    print("\n5. Checking data in 'tickets' table...")
    try:
        db = SessionLocal()
        try:
            ticket_count = db.query(TicketModel).count()
            print(f"✅ Found {ticket_count} ticket(s) in database")
            
            if ticket_count > 0:
                # Show first few tickets
                tickets = db.query(TicketModel).limit(5).all()
                print("\n   Sample tickets:")
                for ticket in tickets:
                    print(f"   - ID: {ticket.id}, Title: {ticket.title}, Status: {ticket.status}")
        finally:
            db.close()
    except Exception as e:
        print(f"❌ Error checking data: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("✅ Database check completed successfully!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = check_database()
    sys.exit(0 if success else 1)



