"""
SKU Pydantic schemas for request/response validation.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator, ConfigDict
import re


class SKUBase(BaseModel):
    """Base schema for SKU with common fields."""
    sku_code: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Unique SKU code/identifier"
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="SKU name/variant description"
    )
    price: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="SKU price (must be positive)"
    )
    quantity: int = Field(
        ...,
        ge=0,
        description="Available quantity (must be non-negative)"
    )
    attributes: Optional[Dict[str, Any]] = Field(
        None,
        description="Variant attributes (e.g., color, size)"
    )
    is_active: bool = Field(
        default=True,
        description="Whether the SKU is active"
    )


class SKUCreate(SKUBase):
    """Schema for creating a new SKU."""
    
    @field_validator('sku_code')
    @classmethod
    def validate_sku_code(cls, v: str) -> str:
        """Validate SKU code format."""
        if not v or not v.strip():
            raise ValueError('SKU code cannot be empty or whitespace only')
        v = v.strip().upper()
        # Allow alphanumeric characters, hyphens, and underscores
        if not re.match(r'^[A-Z0-9_-]+$', v):
            raise ValueError('SKU code can only contain letters, numbers, hyphens, and underscores')
        return v
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Validate that name is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError('SKU name cannot be empty or whitespace only')
        return v.strip()
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sku_code": "IPHONE15-128GB-BLK",
                "name": "iPhone 15 - 128GB - Black",
                "price": 999.99,
                "quantity": 100,
                "attributes": {
                    "color": "Black",
                    "storage": "128GB"
                },
                "is_active": True
            }
        }
    )


class SKUUpdate(BaseModel):
    """Schema for updating an existing SKU."""
    sku_code: Optional[str] = Field(
        None,
        min_length=1,
        max_length=50,
        description="Unique SKU code/identifier"
    )
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="SKU name/variant description"
    )
    price: Optional[Decimal] = Field(
        None,
        gt=0,
        decimal_places=2,
        description="SKU price (must be positive)"
    )
    quantity: Optional[int] = Field(
        None,
        ge=0,
        description="Available quantity (must be non-negative)"
    )
    attributes: Optional[Dict[str, Any]] = Field(
        None,
        description="Variant attributes (e.g., color, size)"
    )
    is_active: Optional[bool] = Field(
        None,
        description="Whether the SKU is active"
    )
    
    @field_validator('sku_code')
    @classmethod
    def validate_sku_code(cls, v: Optional[str]) -> Optional[str]:
        """Validate SKU code format if provided."""
        if v is not None:
            if not v.strip():
                raise ValueError('SKU code cannot be empty or whitespace only')
            v = v.strip().upper()
            if not re.match(r'^[A-Z0-9_-]+$', v):
                raise ValueError('SKU code can only contain letters, numbers, hyphens, and underscores')
        return v
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate that name is not empty or whitespace only if provided."""
        if v is not None:
            if not v.strip():
                raise ValueError('SKU name cannot be empty or whitespace only')
            return v.strip()
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "price": 899.99,
                "quantity": 150,
                "is_active": True
            }
        }
    )


class ProductInfo(BaseModel):
    """Nested product info for SKU response."""
    id: int = Field(..., description="Product ID")
    name: str = Field(..., description="Product name")
    
    model_config = ConfigDict(from_attributes=True)


class SKUResponse(BaseModel):
    """Schema for SKU response."""
    id: int = Field(..., description="SKU ID")
    product_id: int = Field(..., description="Product ID")
    product: ProductInfo = Field(..., description="Product information")
    sku_code: str = Field(..., description="Unique SKU code")
    name: str = Field(..., description="SKU name")
    price: Decimal = Field(..., description="SKU price")
    quantity: int = Field(..., description="Available quantity")
    attributes: Optional[Dict[str, Any]] = Field(None, description="Variant attributes")
    is_active: bool = Field(..., description="Whether the SKU is active")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "product_id": 1,
                "product": {
                    "id": 1,
                    "name": "iPhone 15"
                },
                "sku_code": "IPHONE15-128GB-BLK",
                "name": "iPhone 15 - 128GB - Black",
                "price": "999.99",
                "quantity": 100,
                "attributes": {
                    "color": "Black",
                    "storage": "128GB"
                },
                "is_active": True,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
    )


class SKUListResponse(BaseModel):
    """Schema for list of SKUs response."""
    skus: List[SKUResponse] = Field(..., description="List of SKUs")
    total: int = Field(..., description="Total number of SKUs")
    product_id: int = Field(..., description="Product ID these SKUs belong to")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "skus": [
                    {
                        "id": 1,
                        "product_id": 1,
                        "product": {
                            "id": 1,
                            "name": "iPhone 15"
                        },
                        "sku_code": "IPHONE15-128GB-BLK",
                        "name": "iPhone 15 - 128GB - Black",
                        "price": "999.99",
                        "quantity": 100,
                        "attributes": {"color": "Black", "storage": "128GB"},
                        "is_active": True,
                        "created_at": "2024-01-15T10:30:00",
                        "updated_at": "2024-01-15T10:30:00"
                    }
                ],
                "total": 1,
                "product_id": 1
            }
        }
    )

