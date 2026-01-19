"""Test script to verify ticket saving"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.infrastructure.database.base import SessionLocal
from app.infrastructure.database.models import TicketModel
from app.domain.entities.ticket import Ticket, TicketPriority, TicketStatus, TicketCategory
from app.infrastructure.repositories.ticket_repository_db import TicketRepositoryDB
from datetime import datetime

def test_ticket_save():
    """Test saving a ticket to database"""
    db = SessionLocal()
    try:
        print("=" * 60)
        print("🧪 Testing Ticket Save")
        print("=" * 60)
        
        # Create repository
        repo = TicketRepositoryDB(db)
        
        # Create test ticket
        test_ticket = Ticket(
            id="",
            title="Test Ticket",
            description="This is a test ticket",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            category=TicketCategory.OTHER,
            created_by="test-user-id",
            created_by_name="Test User",
            created_by_email="test@example.com",
            assigned_to=None,
            assigned_to_name=None,
            estimated_time=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            comments=[]
        )
        
        print(f"\n📝 Creating ticket: {test_ticket.title}")
        
        # Save ticket
        import asyncio
        saved_ticket = asyncio.run(repo.create(test_ticket))
        
        print(f"\n✅ Ticket created with ID: {saved_ticket.id}")
        
        # Verify ticket exists in database
        print(f"\n🔍 Verifying ticket in database...")
        db2 = SessionLocal()
        try:
            found_ticket = db2.query(TicketModel).filter(TicketModel.id == saved_ticket.id).first()
            if found_ticket:
                print(f"✅ Ticket found in database!")
                print(f"   ID: {found_ticket.id}")
                print(f"   Title: {found_ticket.title}")
                print(f"   Status: {found_ticket.status}")
            else:
                print(f"❌ Ticket NOT found in database!")
        finally:
            db2.close()
        
        # Count all tickets
        all_tickets = db.query(TicketModel).all()
        print(f"\n📊 Total tickets in database: {len(all_tickets)}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_ticket_save()



