"""
Routers package initialization.
"""

from app.routers.categories import router as categories_router
from app.routers.products import router as products_router
from app.routers.skus import router as skus_router

__all__ = ["categories_router", "products_router", "skus_router"]

