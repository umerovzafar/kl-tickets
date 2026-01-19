"""Create todo_columns table migration script"""
import sys
sys.path.insert(0, 'D:\\work\\Проекты\\tickets\\backend')

from sqlalchemy import text
from app.infrastructure.database.base import SessionLocal

def create_todo_columns_table():
    """Create todo_columns table"""
    db = SessionLocal()
    try:
        print("🔍 Checking if todo_columns table exists...")
        
        # Check if table exists
        result = db.execute(text("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'todo_columns'
            );
        """))
        table_exists = result.fetchone()[0]
        
        if table_exists:
            print("✅ Table 'todo_columns' already exists")
            return
        
        print("➕ Creating 'todo_columns' table...")
        db.execute(text("""
            CREATE TABLE todo_columns (
                id VARCHAR(36) PRIMARY KEY,
                column_id VARCHAR(100) UNIQUE NOT NULL,
                title VARCHAR(255) NOT NULL,
                status VARCHAR(100) NOT NULL,
                color VARCHAR(50) NOT NULL DEFAULT 'primary',
                background_image TEXT,
                order_index VARCHAR(10) NOT NULL DEFAULT '0',
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW()
            );
        """))
        
        # Create indexes
        db.execute(text("""
            CREATE INDEX ix_todo_columns_column_id ON todo_columns(column_id);
        """))
        db.execute(text("""
            CREATE INDEX ix_todo_columns_status ON todo_columns(status);
        """))
        
        db.commit()
        print("✅ Successfully created 'todo_columns' table with indexes")
        
    except Exception as e:
        print(f"❌ Error creating table: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Running migration to create todo_columns table...")
    try:
        create_todo_columns_table()
        print("✅ Migration completed successfully!")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)



