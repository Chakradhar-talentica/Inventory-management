"""
Product Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.schemas.common import PaginationMeta


class ProductBase(BaseModel):
    """Base schema for product with common fields."""
    name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Product name"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Product description"
    )
    brand: Optional[str] = Field(
        None,
        max_length=100,
        description="Brand name"
    )
    is_active: bool = Field(
        default=True,
        description="Whether the product is active"
    )


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    category_id: int = Field(
        ...,
        gt=0,
        description="ID of the category this product belongs to"
    )
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Validate that name is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError('Product name cannot be empty or whitespace only')
        return v.strip()
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "iPhone 15",
                "description": "Latest Apple smartphone with A17 chip",
                "brand": "Apple",
                "category_id": 1,
                "is_active": True
            }
        }
    )


class ProductUpdate(BaseModel):
    """Schema for updating an existing product."""
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Product name"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Product description"
    )
    brand: Optional[str] = Field(
        None,
        max_length=100,
        description="Brand name"
    )
    category_id: Optional[int] = Field(
        None,
        gt=0,
        description="ID of the category this product belongs to"
    )
    is_active: Optional[bool] = Field(
        None,
        description="Whether the product is active"
    )
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate that name is not empty or whitespace only if provided."""
        if v is not None:
            if not v.strip():
                raise ValueError('Product name cannot be empty or whitespace only')
            return v.strip()
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "iPhone 15 Pro",
                "description": "Updated description",
                "is_active": True
            }
        }
    )


class CategoryInfo(BaseModel):
    """Nested category info for product response."""
    id: int = Field(..., description="Category ID")
    name: str = Field(..., description="Category name")
    
    model_config = ConfigDict(from_attributes=True)


class ProductResponse(BaseModel):
    """Schema for product response."""
    id: int = Field(..., description="Product ID")
    name: str = Field(..., description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    brand: Optional[str] = Field(None, description="Brand name")
    category_id: int = Field(..., description="Category ID")
    category: CategoryInfo = Field(..., description="Category information")
    is_active: bool = Field(..., description="Whether the product is active")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "iPhone 15",
                "description": "Latest Apple smartphone",
                "brand": "Apple",
                "category_id": 1,
                "category": {
                    "id": 1,
                    "name": "Electronics"
                },
                "is_active": True,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
    )


class ProductListResponse(BaseModel):
    """Schema for list of products response (without pagination)."""
    products: List[ProductResponse] = Field(..., description="List of products")
    total: int = Field(..., description="Total number of products")


class PaginatedProductResponse(BaseModel):
    """Schema for paginated products response."""
    products: List[ProductResponse] = Field(..., description="List of products")
    pagination: PaginationMeta = Field(..., description="Pagination metadata")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "products": [
                    {
                        "id": 1,
                        "name": "iPhone 15",
                        "description": "Latest Apple smartphone",
                        "brand": "Apple",
                        "category_id": 1,
                        "category": {
                            "id": 1,
                            "name": "Electronics"
                        },
                        "is_active": True,
                        "created_at": "2024-01-15T10:30:00",
                        "updated_at": "2024-01-15T10:30:00"
                    }
                ],
                "pagination": {
                    "total": 50,
                    "page": 1,
                    "page_size": 10,
                    "total_pages": 5,
                    "has_next": True,
                    "has_previous": False
                }
            }
        }
    )

