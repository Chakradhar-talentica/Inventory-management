"""
Product service for business logic.
"""

from typing import List, Optional, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from app.exceptions import NotFoundException, ValidationException
from app.services.category_service import CategoryService


class ProductService:
    """Service class for product operations."""
    
    @staticmethod
    def get_all(
        db: Session,
        search: Optional[str] = None,
        category_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 10
    ) -> Tuple[List[Product], int]:
        """
        Get products with optional search, filter, and pagination.
        
        Args:
            db: Database session
            search: Optional search term for product name
            category_id: Optional category ID filter
            page: Page number (1-indexed)
            page_size: Number of items per page
            
        Returns:
            Tuple of (list of products, total count)
        """
        query = db.query(Product).options(joinedload(Product.category))
        
        # Apply search filter
        if search:
            search_term = f"%{search}%"
            query = query.filter(Product.name.ilike(search_term))
        
        # Apply category filter
        if category_id:
            query = query.filter(Product.category_id == category_id)
        
        # Get total count before pagination
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        products = query.order_by(Product.created_at.desc()).offset(offset).limit(page_size).all()
        
        return products, total
    
    @staticmethod
    def get_by_id(db: Session, product_id: int) -> Product:
        """
        Get a product by ID.
        
        Args:
            db: Database session
            product_id: Product ID
            
        Returns:
            Product instance
            
        Raises:
            NotFoundException: If product not found
        """
        product = db.query(Product).options(
            joinedload(Product.category)
        ).filter(Product.id == product_id).first()
        
        if not product:
            raise NotFoundException("Product", product_id)
        return product
    
    @staticmethod
    def create(db: Session, product_data: ProductCreate) -> Product:
        """
        Create a new product.
        
        Args:
            db: Database session
            product_data: Product creation data
            
        Returns:
            Created product instance
            
        Raises:
            ValidationException: If category doesn't exist
        """
        # Verify category exists
        if not CategoryService.exists(db, product_data.category_id):
            raise ValidationException(
                f"Category with ID {product_data.category_id} does not exist",
                {"field": "category_id", "value": product_data.category_id}
            )
        
        product = Product(
            name=product_data.name,
            description=product_data.description,
            brand=product_data.brand,
            category_id=product_data.category_id,
            is_active=product_data.is_active
        )
        
        db.add(product)
        db.commit()
        db.refresh(product)
        
        # Load category relationship
        return ProductService.get_by_id(db, product.id)
    
    @staticmethod
    def update(db: Session, product_id: int, product_data: ProductUpdate) -> Product:
        """
        Update an existing product.
        
        Args:
            db: Database session
            product_id: Product ID to update
            product_data: Product update data
            
        Returns:
            Updated product instance
            
        Raises:
            NotFoundException: If product not found
            ValidationException: If new category doesn't exist
        """
        product = ProductService.get_by_id(db, product_id)
        
        # Verify new category exists if provided
        if product_data.category_id and product_data.category_id != product.category_id:
            if not CategoryService.exists(db, product_data.category_id):
                raise ValidationException(
                    f"Category with ID {product_data.category_id} does not exist",
                    {"field": "category_id", "value": product_data.category_id}
                )
        
        # Update only provided fields
        update_data = product_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        db.commit()
        db.refresh(product)
        
        return ProductService.get_by_id(db, product.id)
    
    @staticmethod
    def delete(db: Session, product_id: int) -> bool:
        """
        Delete a product and its associated SKUs.
        
        Args:
            db: Database session
            product_id: Product ID to delete
            
        Returns:
            True if deleted successfully
            
        Raises:
            NotFoundException: If product not found
        """
        product = ProductService.get_by_id(db, product_id)
        
        db.delete(product)
        db.commit()
        return True
    
    @staticmethod
    def exists(db: Session, product_id: int) -> bool:
        """
        Check if a product exists.
        
        Args:
            db: Database session
            product_id: Product ID
            
        Returns:
            True if product exists, False otherwise
        """
        return db.query(Product).filter(Product.id == product_id).first() is not None

