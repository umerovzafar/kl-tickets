"""Script to clear all tickets, comments, and todos from database"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.infrastructure.database.base import SessionLocal
from app.infrastructure.database.models import (
    TicketModel, 
    CommentModel, 
    TodoModel,
    TodoCommentModel,
    TodoListItemModel,
    TodoAttachmentModel,
    TodoAssignmentModel,
    TodoTagModel
)

def clear_database():
    """Clear all tickets, comments, and todos from database"""
    print("=" * 60)
    print("🗑️  Database Cleanup Tool")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        # Count records before deletion
        print("\n📊 Current database state:")
        ticket_count = db.query(TicketModel).count()
        comment_count = db.query(CommentModel).count()
        todo_count = db.query(TodoModel).count()
        todo_comment_count = db.query(TodoCommentModel).count()
        todo_list_item_count = db.query(TodoListItemModel).count()
        todo_attachment_count = db.query(TodoAttachmentModel).count()
        todo_assignment_count = db.query(TodoAssignmentModel).count()
        todo_tag_count = db.query(TodoTagModel).count()
        
        print(f"   Tickets: {ticket_count}")
        print(f"   Comments: {comment_count}")
        print(f"   Todos: {todo_count}")
        print(f"   Todo Comments: {todo_comment_count}")
        print(f"   Todo List Items: {todo_list_item_count}")
        print(f"   Todo Attachments: {todo_attachment_count}")
        print(f"   Todo Assignments: {todo_assignment_count}")
        print(f"   Todo Tags: {todo_tag_count}")
        
        if ticket_count == 0 and comment_count == 0 and todo_count == 0:
            print("\n✅ Database is already empty!")
            return True
        
        # Confirm deletion
        print("\n⚠️  WARNING: This will delete ALL tickets, comments, and todos!")
        print("   This action cannot be undone!")
        
        # Delete in correct order (child records first)
        print("\n🗑️  Deleting records...")
        
        # Delete todo-related records first (they have foreign keys)
        print("   Deleting todo assignments...")
        db.query(TodoAssignmentModel).delete()
        
        print("   Deleting todo tags...")
        db.query(TodoTagModel).delete()
        
        print("   Deleting todo attachments...")
        db.query(TodoAttachmentModel).delete()
        
        print("   Deleting todo list items...")
        db.query(TodoListItemModel).delete()
        
        print("   Deleting todo comments...")
        db.query(TodoCommentModel).delete()
        
        print("   Deleting todos...")
        db.query(TodoModel).delete()
        
        # Delete comments (they reference tickets)
        print("   Deleting comments...")
        db.query(CommentModel).delete()
        
        # Delete tickets
        print("   Deleting tickets...")
        db.query(TicketModel).delete()
        
        # Commit all deletions
        db.commit()
        
        print("\n✅ All records deleted successfully!")
        
        # Verify deletion
        print("\n📊 Database state after cleanup:")
        ticket_count = db.query(TicketModel).count()
        comment_count = db.query(CommentModel).count()
        todo_count = db.query(TodoModel).count()
        
        print(f"   Tickets: {ticket_count}")
        print(f"   Comments: {comment_count}")
        print(f"   Todos: {todo_count}")
        
        if ticket_count == 0 and comment_count == 0 and todo_count == 0:
            print("\n✅ Database cleanup completed successfully!")
            return True
        else:
            print("\n⚠️  Warning: Some records may still exist")
            return False
            
    except Exception as e:
        print(f"\n❌ Error during cleanup: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = clear_database()
    sys.exit(0 if success else 1)



