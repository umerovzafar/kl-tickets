"""Script to check database connection"""
import sys
from app.infrastructure.config.settings import settings
from sqlalchemy import create_engine, text

def check_connection():
    """Check database connection"""
    print("=" * 60)
    print("Database Connection Check")
    print("=" * 60)
    
    print(f"\n📋 Configuration:")
    print(f"   Database Type: {settings.DATABASE_TYPE}")
    print(f"   Host: {settings.DB_HOST}")
    print(f"   Port: {settings.DB_PORT}")
    print(f"   Database: {settings.DB_NAME}")
    print(f"   User: {settings.DB_USER}")
    print(f"   Password: {'*' * len(settings.DB_PASSWORD) if settings.DB_PASSWORD else 'NOT SET'}")
    
    try:
        database_url = settings.get_database_url()
        print(f"\n🔌 Connection URL: postgresql://{settings.DB_USER}:***@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
        
        print(f"\n🔄 Attempting to connect...")
        
        # First, connect to postgres database to check if target database exists
        postgres_url = f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
        postgres_engine = create_engine(postgres_url, pool_pre_ping=True)
        
        with postgres_engine.connect() as conn:
            # Check if target database exists
            result = conn.execute(text("SELECT datname FROM pg_database WHERE datname = :db_name"), {"db_name": settings.DB_NAME})
            db_exists = result.fetchone()
            if not db_exists:
                print(f"\n❌ Database '{settings.DB_NAME}' does NOT exist")
                print(f"\n💡 Create it with:")
                print(f"   psql -U {settings.DB_USER} -c \"CREATE DATABASE {settings.DB_NAME};\"")
                return False
            print(f"\n✅ Database '{settings.DB_NAME}' exists")
        
        # Now connect to target database
        engine = create_engine(database_url, pool_pre_ping=True)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connection to '{settings.DB_NAME}' successful!")
            print(f"\n📊 PostgreSQL Version:")
            print(f"   {version}")
            
            # Check tables
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result.fetchall()]
            if tables:
                print(f"\n📋 Existing tables: {', '.join(tables)}")
            else:
                print(f"\n⚠️  No tables found. Run the application to create them.")
            
            return True
            
    except Exception as e:
        print(f"\n❌ Connection failed!")
        print(f"\n🔍 Error details:")
        print(f"   {type(e).__name__}: {str(e)}")
        
        print(f"\n💡 Troubleshooting steps:")
        print(f"   1. Verify PostgreSQL is running:")
        print(f"      Windows: net start postgresql-x64-14")
        print(f"      Linux/Mac: sudo systemctl status postgresql")
        print(f"   2. Check if password is correct for user '{settings.DB_USER}'")
        print(f"   3. Verify database '{settings.DB_NAME}' exists")
        print(f"   4. Check firewall settings (port {settings.DB_PORT})")
        print(f"   5. Review .env file settings")
        
        return False

if __name__ == "__main__":
    success = check_connection()
    sys.exit(0 if success else 1)

