"""
Category API routes.
"""

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse
)
from app.schemas.common import MessageResponse
from app.services.category_service import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
    responses={
        404: {"description": "Category not found"},
        409: {"description": "Conflict - duplicate entry"},
        422: {"description": "Validation error"}
    }
)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category",
    description="Create a new product category. Category name must be unique."
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db)
) -> CategoryResponse:
    """Create a new category."""
    category = CategoryService.create(db, category_data)
    return CategoryResponse.model_validate(category)


@router.get(
    "",
    response_model=CategoryListResponse,
    summary="List all categories",
    description="Retrieve a list of all product categories."
)
def list_categories(
    db: Session = Depends(get_db)
) -> CategoryListResponse:
    """Get all categories."""
    categories = CategoryService.get_all(db)
    return CategoryListResponse(
        categories=[CategoryResponse.model_validate(c) for c in categories],
        total=len(categories)
    )


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Get a category by ID",
    description="Retrieve a specific category by its ID."
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db)
) -> CategoryResponse:
    """Get a category by ID."""
    category = CategoryService.get_by_id(db, category_id)
    return CategoryResponse.model_validate(category)


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Update a category",
    description="Update an existing category. Only provided fields will be updated."
)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db)
) -> CategoryResponse:
    """Update a category."""
    category = CategoryService.update(db, category_id, category_data)
    return CategoryResponse.model_validate(category)


@router.delete(
    "/{category_id}",
    response_model=MessageResponse,
    summary="Delete a category",
    description="Delete a category. Cannot delete a category that has associated products."
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """Delete a category."""
    CategoryService.delete(db, category_id)
    return MessageResponse(message=f"Category with ID {category_id} has been deleted successfully")

