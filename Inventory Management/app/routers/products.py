"""
Product API routes.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
import math

from app.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    PaginatedProductResponse
)
from app.schemas.common import MessageResponse, PaginationMeta
from app.services.product_service import ProductService
from app.config import get_settings

settings = get_settings()

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    responses={
        404: {"description": "Product not found"},
        400: {"description": "Bad request - validation error"},
        422: {"description": "Validation error"}
    }
)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product",
    description="Create a new product. Product must belong to an existing category."
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """Create a new product."""
    product = ProductService.create(db, product_data)
    return ProductResponse.model_validate(product)


@router.get(
    "",
    response_model=PaginatedProductResponse,
    summary="List products with search, filter, and pagination",
    description="""
    Retrieve a paginated list of products with optional search and filter.
    
    - **search**: Search products by name (case-insensitive partial match)
    - **category_id**: Filter products by category
    - **page**: Page number (1-indexed, default: 1)
    - **page_size**: Number of items per page (1-100, default: 10)
    """
)
def list_products(
    search: Optional[str] = Query(None, description="Search products by name"),
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(
        default=settings.DEFAULT_PAGE_SIZE,
        ge=1,
        le=settings.MAX_PAGE_SIZE,
        description="Number of items per page"
    ),
    db: Session = Depends(get_db)
) -> PaginatedProductResponse:
    """Get all products with optional search, filter, and pagination."""
    products, total = ProductService.get_all(
        db,
        search=search,
        category_id=category_id,
        page=page,
        page_size=page_size
    )
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    return PaginatedProductResponse(
        products=[ProductResponse.model_validate(p) for p in products],
        pagination=PaginationMeta(
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1
        )
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get a product by ID",
    description="Retrieve a specific product by its ID, including category information."
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """Get a product by ID."""
    product = ProductService.get_by_id(db, product_id)
    return ProductResponse.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update a product",
    description="Update an existing product. Only provided fields will be updated."
)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """Update a product."""
    product = ProductService.update(db, product_id, product_data)
    return ProductResponse.model_validate(product)


@router.delete(
    "/{product_id}",
    response_model=MessageResponse,
    summary="Delete a product",
    description="Delete a product and all its associated SKUs."
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """Delete a product."""
    ProductService.delete(db, product_id)
    return MessageResponse(message=f"Product with ID {product_id} has been deleted successfully")

