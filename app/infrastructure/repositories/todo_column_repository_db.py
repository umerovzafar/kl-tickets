"""Todo column repository implementation with database"""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.domain.repositories.todo_repository import TodoRepository
from app.infrastructure.database.models import TodoColumnModel


class TodoColumnRepositoryDB:
    """Todo column repository implementation with PostgreSQL database"""

    def __init__(self, db: Session):
        self.db = db

    async def get_all(self) -> List[TodoColumnModel]:
        """Get all columns ordered by order_index"""
        return self.db.query(TodoColumnModel).order_by(TodoColumnModel.order_index).all()

    async def get_by_column_id(self, column_id: str) -> Optional[TodoColumnModel]:
        """Get column by column_id"""
        return self.db.query(TodoColumnModel).filter(TodoColumnModel.column_id == column_id).first()

    async def create(self, column_data: dict) -> TodoColumnModel:
        """Create a new column"""
        column_model = TodoColumnModel(**column_data)
        self.db.add(column_model)
        self.db.flush()
        self.db.commit()
        self.db.refresh(column_model)
        return column_model

    async def update(self, column_id: str, column_data: dict) -> Optional[TodoColumnModel]:
        """Update a column"""
        column_model = await self.get_by_column_id(column_id)
        if not column_model:
            return None
        
        for key, value in column_data.items():
            if value is not None:
                setattr(column_model, key, value)
        
        self.db.flush()
        self.db.commit()
        self.db.refresh(column_model)
        return column_model

    async def delete(self, column_id: str) -> bool:
        """Delete a column"""
        column_model = await self.get_by_column_id(column_id)
        if not column_model:
            return False
        
        self.db.delete(column_model)
        self.db.flush()
        self.db.commit()
        return True

    async def delete_all(self) -> int:
        """Delete all columns (for reset)"""
        count = self.db.query(TodoColumnModel).delete()
        self.db.flush()
        self.db.commit()
        return count

    async def bulk_create(self, columns_data: List[dict]) -> List[TodoColumnModel]:
        """Create multiple columns at once"""
        # Delete all existing columns first
        await self.delete_all()
        
        # Create new columns
        column_models = []
        for column_data in columns_data:
            column_model = TodoColumnModel(**column_data)
            self.db.add(column_model)
            column_models.append(column_model)
        
        self.db.flush()
        self.db.commit()
        
        # Refresh all models
        for column_model in column_models:
            self.db.refresh(column_model)
        
        return column_models



