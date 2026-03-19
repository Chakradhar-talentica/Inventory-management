"""
SKU service for business logic.
"""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError

from app.models.sku import SKU
from app.schemas.sku import SKUCreate, SKUUpdate
from app.exceptions import NotFoundException, ConflictException, ValidationException
from app.services.product_service import ProductService


class SKUService:
    """Service class for SKU operations."""
    
    @staticmethod
    def get_all_by_product(db: Session, product_id: int) -> List[SKU]:
        """
        Get all SKUs for a product.
        
        Args:
            db: Database session
            product_id: Product ID
            
        Returns:
            List of SKUs for the product
            
        Raises:
            NotFoundException: If product not found
        """
        # Verify product exists
        ProductService.get_by_id(db, product_id)
        
        return db.query(SKU).options(
            joinedload(SKU.product)
        ).filter(SKU.product_id == product_id).order_by(SKU.created_at.desc()).all()
    
    @staticmethod
    def get_by_id(db: Session, sku_id: int) -> SKU:
        """
        Get a SKU by ID.
        
        Args:
            db: Database session
            sku_id: SKU ID
            
        Returns:
            SKU instance
            
        Raises:
            NotFoundException: If SKU not found
        """
        sku = db.query(SKU).options(
            joinedload(SKU.product)
        ).filter(SKU.id == sku_id).first()
        
        if not sku:
            raise NotFoundException("SKU", sku_id)
        return sku
    
    @staticmethod
    def get_by_code(db: Session, sku_code: str) -> Optional[SKU]:
        """
        Get a SKU by code.
        
        Args:
            db: Database session
            sku_code: SKU code
            
        Returns:
            SKU instance or None
        """
        return db.query(SKU).filter(SKU.sku_code == sku_code).first()
    
    @staticmethod
    def create(db: Session, product_id: int, sku_data: SKUCreate) -> SKU:
        """
        Create a new SKU for a product.
        
        Args:
            db: Database session
            product_id: Product ID
            sku_data: SKU creation data
            
        Returns:
            Created SKU instance
            
        Raises:
            NotFoundException: If product not found
            ConflictException: If SKU code already exists
        """
        # Verify product exists
        ProductService.get_by_id(db, product_id)
        
        # Check if SKU code already exists
        existing = SKUService.get_by_code(db, sku_data.sku_code)
        if existing:
            raise ConflictException(
                f"SKU with code '{sku_data.sku_code}' already exists",
                {"field": "sku_code", "value": sku_data.sku_code}
            )
        
        sku = SKU(
            product_id=product_id,
            sku_code=sku_data.sku_code,
            name=sku_data.name,
            price=sku_data.price,
            quantity=sku_data.quantity,
            attributes=sku_data.attributes,
            is_active=sku_data.is_active
        )
        
        try:
            db.add(sku)
            db.commit()
            db.refresh(sku)
            return SKUService.get_by_id(db, sku.id)
        except IntegrityError:
            db.rollback()
            raise ConflictException(
                f"SKU with code '{sku_data.sku_code}' already exists",
                {"field": "sku_code", "value": sku_data.sku_code}
            )
    
    @staticmethod
    def update(db: Session, sku_id: int, sku_data: SKUUpdate) -> SKU:
        """
        Update an existing SKU.
        
        Args:
            db: Database session
            sku_id: SKU ID to update
            sku_data: SKU update data
            
        Returns:
            Updated SKU instance
            
        Raises:
            NotFoundException: If SKU not found
            ConflictException: If new SKU code already exists
        """
        sku = SKUService.get_by_id(db, sku_id)
        
        # Check if new SKU code conflicts with existing
        if sku_data.sku_code and sku_data.sku_code != sku.sku_code:
            existing = SKUService.get_by_code(db, sku_data.sku_code)
            if existing:
                raise ConflictException(
                    f"SKU with code '{sku_data.sku_code}' already exists",
                    {"field": "sku_code", "value": sku_data.sku_code}
                )
        
        # Update only provided fields
        update_data = sku_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(sku, field, value)
        
        try:
            db.commit()
            db.refresh(sku)
            return SKUService.get_by_id(db, sku.id)
        except IntegrityError:
            db.rollback()
            raise ConflictException(
                f"SKU with code '{sku_data.sku_code}' already exists",
                {"field": "sku_code", "value": sku_data.sku_code}
            )
    
    @staticmethod
    def delete(db: Session, sku_id: int) -> bool:
        """
        Delete a SKU.
        
        Args:
            db: Database session
            sku_id: SKU ID to delete
            
        Returns:
            True if deleted successfully
            
        Raises:
            NotFoundException: If SKU not found
        """
        sku = SKUService.get_by_id(db, sku_id)
        
        db.delete(sku)
        db.commit()
        return True

