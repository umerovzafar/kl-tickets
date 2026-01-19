"""Simple script to clear database"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.infrastructure.database.base import SessionLocal, engine
from sqlalchemy import text

def clear_all():
    db = SessionLocal()
    try:
        print("Deleting all tickets, comments, and todos...")
        
        # Delete in correct order
        db.execute(text("DELETE FROM todo_assignments"))
        db.execute(text("DELETE FROM todo_tags"))
        db.execute(text("DELETE FROM todo_attachments"))
        db.execute(text("DELETE FROM todo_list_items"))
        db.execute(text("DELETE FROM todo_comments"))
        db.execute(text("DELETE FROM todos"))
        db.execute(text("DELETE FROM comments"))
        db.execute(text("DELETE FROM tickets"))
        
        db.commit()
        print("✅ All records deleted!")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    clear_all()



