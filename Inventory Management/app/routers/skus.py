"""
SKU API routes.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.sku import (
    SKUCreate,
    SKUUpdate,
    SKUResponse,
    SKUListResponse
)
from app.schemas.common import MessageResponse
from app.services.sku_service import SKUService

router = APIRouter(
    tags=["SKUs"],
    responses={
        404: {"description": "SKU or Product not found"},
        409: {"description": "Conflict - duplicate SKU code"},
        422: {"description": "Validation error"}
    }
)


@router.post(
    "/products/{product_id}/skus",
    response_model=SKUResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a SKU to a product",
    description="Create a new SKU (Stock Keeping Unit) for a product. SKU code must be unique across all products."
)
def create_sku(
    product_id: int,
    sku_data: SKUCreate,
    db: Session = Depends(get_db)
) -> SKUResponse:
    """Create a new SKU for a product."""
    sku = SKUService.create(db, product_id, sku_data)
    return SKUResponse.model_validate(sku)


@router.get(
    "/products/{product_id}/skus",
    response_model=SKUListResponse,
    summary="Get all SKUs for a product",
    description="Retrieve all SKUs (variants) associated with a specific product."
)
def list_skus(
    product_id: int,
    db: Session = Depends(get_db)
) -> SKUListResponse:
    """Get all SKUs for a product."""
    skus = SKUService.get_all_by_product(db, product_id)
    return SKUListResponse(
        skus=[SKUResponse.model_validate(s) for s in skus],
        total=len(skus),
        product_id=product_id
    )


@router.get(
    "/skus/{sku_id}",
    response_model=SKUResponse,
    summary="Get a SKU by ID",
    description="Retrieve a specific SKU by its ID."
)
def get_sku(
    sku_id: int,
    db: Session = Depends(get_db)
) -> SKUResponse:
    """Get a SKU by ID."""
    sku = SKUService.get_by_id(db, sku_id)
    return SKUResponse.model_validate(sku)


@router.put(
    "/skus/{sku_id}",
    response_model=SKUResponse,
    summary="Update a SKU",
    description="Update an existing SKU. Only provided fields will be updated."
)
def update_sku(
    sku_id: int,
    sku_data: SKUUpdate,
    db: Session = Depends(get_db)
) -> SKUResponse:
    """Update a SKU."""
    sku = SKUService.update(db, sku_id, sku_data)
    return SKUResponse.model_validate(sku)


@router.delete(
    "/skus/{sku_id}",
    response_model=MessageResponse,
    summary="Delete a SKU",
    description="Delete a SKU from the system."
)
def delete_sku(
    sku_id: int,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """Delete a SKU."""
    SKUService.delete(db, sku_id)
    return MessageResponse(message=f"SKU with ID {sku_id} has been deleted successfully")

