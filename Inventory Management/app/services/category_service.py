"""
Category service for business logic.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.exceptions import NotFoundException, ConflictException


class CategoryService:
    """Service class for category operations."""
    
    @staticmethod
    def get_all(db: Session) -> List[Category]:
        """
        Get all categories.
        
        Args:
            db: Database session
            
        Returns:
            List of all categories
        """
        return db.query(Category).order_by(Category.name).all()
    
    @staticmethod
    def get_by_id(db: Session, category_id: int) -> Category:
        """
        Get a category by ID.
        
        Args:
            db: Database session
            category_id: Category ID
            
        Returns:
            Category instance
            
        Raises:
            NotFoundException: If category not found
        """
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise NotFoundException("Category", category_id)
        return category
    
    @staticmethod
    def get_by_name(db: Session, name: str) -> Optional[Category]:
        """
        Get a category by name.
        
        Args:
            db: Database session
            name: Category name
            
        Returns:
            Category instance or None
        """
        return db.query(Category).filter(Category.name == name).first()
    
    @staticmethod
    def create(db: Session, category_data: CategoryCreate) -> Category:
        """
        Create a new category.
        
        Args:
            db: Database session
            category_data: Category creation data
            
        Returns:
            Created category instance
            
        Raises:
            ConflictException: If category with same name already exists
        """
        # Check if category with same name exists
        existing = CategoryService.get_by_name(db, category_data.name)
        if existing:
            raise ConflictException(
                f"Category with name '{category_data.name}' already exists",
                {"field": "name", "value": category_data.name}
            )
        
        category = Category(
            name=category_data.name,
            description=category_data.description
        )
        
        try:
            db.add(category)
            db.commit()
            db.refresh(category)
            return category
        except IntegrityError:
            db.rollback()
            raise ConflictException(
                f"Category with name '{category_data.name}' already exists",
                {"field": "name", "value": category_data.name}
            )
    
    @staticmethod
    def update(db: Session, category_id: int, category_data: CategoryUpdate) -> Category:
        """
        Update an existing category.
        
        Args:
            db: Database session
            category_id: Category ID to update
            category_data: Category update data
            
        Returns:
            Updated category instance
            
        Raises:
            NotFoundException: If category not found
            ConflictException: If new name already exists
        """
        category = CategoryService.get_by_id(db, category_id)
        
        # Check if new name conflicts with existing category
        if category_data.name and category_data.name != category.name:
            existing = CategoryService.get_by_name(db, category_data.name)
            if existing:
                raise ConflictException(
                    f"Category with name '{category_data.name}' already exists",
                    {"field": "name", "value": category_data.name}
                )
        
        # Update only provided fields
        update_data = category_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)
        
        try:
            db.commit()
            db.refresh(category)
            return category
        except IntegrityError:
            db.rollback()
            raise ConflictException(
                f"Category with name '{category_data.name}' already exists",
                {"field": "name", "value": category_data.name}
            )
    
    @staticmethod
    def delete(db: Session, category_id: int) -> bool:
        """
        Delete a category.
        
        Args:
            db: Database session
            category_id: Category ID to delete
            
        Returns:
            True if deleted successfully
            
        Raises:
            NotFoundException: If category not found
            ConflictException: If category has associated products
        """
        category = CategoryService.get_by_id(db, category_id)
        
        # Check if category has products
        if category.products:
            raise ConflictException(
                f"Cannot delete category '{category.name}' because it has {len(category.products)} associated product(s). "
                "Please delete or reassign the products first.",
                {"product_count": len(category.products)}
            )
        
        db.delete(category)
        db.commit()
        return True
    
    @staticmethod
    def exists(db: Session, category_id: int) -> bool:
        """
        Check if a category exists.
        
        Args:
            db: Database session
            category_id: Category ID
            
        Returns:
            True if category exists, False otherwise
        """
        return db.query(Category).filter(Category.id == category_id).first() is not None

