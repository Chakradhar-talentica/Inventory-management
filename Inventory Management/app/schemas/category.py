"""
Category Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, ConfigDict


class CategoryBase(BaseModel):
    """Base schema for category with common fields."""
    name: str = Field(
        ..., 
        min_length=1, 
        max_length=100,
        description="Category name (unique)"
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Category description"
    )


class CategoryCreate(CategoryBase):
    """Schema for creating a new category."""
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Validate that name is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError('Category name cannot be empty or whitespace only')
        return v.strip()
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Electronics",
                "description": "Electronic devices and accessories"
            }
        }
    )


class CategoryUpdate(BaseModel):
    """Schema for updating an existing category."""
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Category name (unique)"
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Category description"
    )
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate that name is not empty or whitespace only if provided."""
        if v is not None:
            if not v.strip():
                raise ValueError('Category name cannot be empty or whitespace only')
            return v.strip()
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Electronics & Gadgets",
                "description": "Updated description for electronics category"
            }
        }
    )


class CategoryResponse(BaseModel):
    """Schema for category response."""
    id: int = Field(..., description="Category ID")
    name: str = Field(..., description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Electronics",
                "description": "Electronic devices and accessories",
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
    )


class CategoryListResponse(BaseModel):
    """Schema for list of categories response."""
    categories: List[CategoryResponse] = Field(..., description="List of categories")
    total: int = Field(..., description="Total number of categories")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "categories": [
                    {
                        "id": 1,
                        "name": "Electronics",
                        "description": "Electronic devices",
                        "created_at": "2024-01-15T10:30:00",
                        "updated_at": "2024-01-15T10:30:00"
                    }
                ],
                "total": 1
            }
        }
    )

