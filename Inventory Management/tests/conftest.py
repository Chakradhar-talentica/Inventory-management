"""
Pytest configuration and fixtures.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with overridden database dependency."""
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    
    with TestClient(app) as test_client:
        yield test_client
    
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_category(client):
    """Create a sample category for testing."""
    response = client.post(
        "/api/v1/categories",
        json={"name": "Electronics", "description": "Electronic devices and gadgets"}
    )
    return response.json()


@pytest.fixture
def sample_product(client, sample_category):
    """Create a sample product for testing."""
    response = client.post(
        "/api/v1/products",
        json={
            "name": "iPhone 15",
            "description": "Latest Apple smartphone",
            "brand": "Apple",
            "category_id": sample_category["id"],
            "is_active": True
        }
    )
    return response.json()


@pytest.fixture
def sample_sku(client, sample_product):
    """Create a sample SKU for testing."""
    response = client.post(
        f"/api/v1/products/{sample_product['id']}/skus",
        json={
            "sku_code": "IPHONE15-128GB-BLK",
            "name": "iPhone 15 - 128GB - Black",
            "price": 999.99,
            "quantity": 100,
            "attributes": {"color": "Black", "storage": "128GB"},
            "is_active": True
        }
    )
    return response.json()

