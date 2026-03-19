"""
SKU (Stock Keeping Unit) ORM model.
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, Numeric, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class SKU(Base):
    """
    SKU model representing sellable variants of products.
    
    Attributes:
        id: Primary key
        product_id: Foreign key to product
        sku_code: Unique SKU identifier code (required)
        name: SKU name/variant description (required)
        price: SKU price (required, must be positive)
        quantity: Available quantity (required, must be non-negative)
        attributes: JSON field for variant attributes (e.g., color, size)
        is_active: Whether SKU is active (default: True)
        created_at: Timestamp when SKU was created
        updated_at: Timestamp when SKU was last updated
        product: Relationship to parent product
    """
    
    __tablename__ = "skus"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    sku_code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    attributes = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    product = relationship("Product", back_populates="skus")
    
    def __repr__(self) -> str:
        return f"<SKU(id={self.id}, sku_code='{self.sku_code}', product_id={self.product_id})>"

