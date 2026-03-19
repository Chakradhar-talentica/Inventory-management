"""
Tests for Product API endpoints.
"""

import pytest
from fastapi import status


class TestCreateProduct:
    """Tests for POST /api/v1/products endpoint."""
    
    def test_create_product_success(self, client, sample_category):
        """Test successful product creation."""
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
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "iPhone 15"
        assert data["description"] == "Latest Apple smartphone"
        assert data["brand"] == "Apple"
        assert data["category_id"] == sample_category["id"]
        assert data["is_active"] is True
        assert "id" in data
        assert "category" in data
        assert data["category"]["name"] == "Electronics"
    
    def test_create_product_minimal(self, client, sample_category):
        """Test product creation with minimal required fields."""
        response = client.post(
            "/api/v1/products",
            json={
                "name": "Basic Product",
                "category_id": sample_category["id"]
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Basic Product"
        assert data["description"] is None
        assert data["brand"] is None
        assert data["is_active"] is True  # Default value
    
    def test_create_product_invalid_category(self, client):
        """Test creating product with non-existent category fails."""
        response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "category_id": 9999
            }
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "does not exist" in response.json()["message"]
    
    def test_create_product_empty_name(self, client, sample_category):
        """Test creating product with empty name fails."""
        response = client.post(
            "/api/v1/products",
            json={
                "name": "   ",
                "category_id": sample_category["id"]
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_product_invalid_category_id(self, client):
        """Test creating product with invalid category_id format."""
        response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "category_id": 0
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestGetProducts:
    """Tests for GET /api/v1/products endpoint."""
    
    def test_list_products_empty(self, client):
        """Test listing products when none exist."""
        response = client.get("/api/v1/products")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["products"] == []
        assert data["pagination"]["total"] == 0
    
    def test_list_products(self, client, sample_product):
        """Test listing products."""
        response = client.get("/api/v1/products")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["products"]) == 1
        assert data["pagination"]["total"] == 1
        assert data["products"][0]["name"] == "iPhone 15"
    
    def test_list_products_pagination(self, client, sample_category):
        """Test product listing with pagination."""
        # Create multiple products
        for i in range(15):
            client.post(
                "/api/v1/products",
                json={
                    "name": f"Product {i}",
                    "category_id": sample_category["id"]
                }
            )
        
        # Test first page
        response = client.get("/api/v1/products?page=1&page_size=5")
        data = response.json()
        
        assert response.status_code == status.HTTP_200_OK
        assert len(data["products"]) == 5
        assert data["pagination"]["total"] == 15
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["page_size"] == 5
        assert data["pagination"]["total_pages"] == 3
        assert data["pagination"]["has_next"] is True
        assert data["pagination"]["has_previous"] is False
        
        # Test second page
        response = client.get("/api/v1/products?page=2&page_size=5")
        data = response.json()
        
        assert data["pagination"]["page"] == 2
        assert data["pagination"]["has_next"] is True
        assert data["pagination"]["has_previous"] is True
        
        # Test last page
        response = client.get("/api/v1/products?page=3&page_size=5")
        data = response.json()
        
        assert data["pagination"]["has_next"] is False
        assert data["pagination"]["has_previous"] is True
    
    def test_list_products_search(self, client, sample_category):
        """Test product search by name."""
        # Create multiple products
        client.post("/api/v1/products", json={"name": "iPhone 15", "category_id": sample_category["id"]})
        client.post("/api/v1/products", json={"name": "iPhone 14", "category_id": sample_category["id"]})
        client.post("/api/v1/products", json={"name": "Samsung Galaxy", "category_id": sample_category["id"]})
        
        # Search for iPhone
        response = client.get("/api/v1/products?search=iPhone")
        data = response.json()
        
        assert response.status_code == status.HTTP_200_OK
        assert data["pagination"]["total"] == 2
        assert all("iPhone" in p["name"] for p in data["products"])
    
    def test_list_products_filter_by_category(self, client):
        """Test product filtering by category."""
        # Create two categories
        cat1 = client.post("/api/v1/categories", json={"name": "Electronics"}).json()
        cat2 = client.post("/api/v1/categories", json={"name": "Apparel"}).json()
        
        # Create products in different categories
        client.post("/api/v1/products", json={"name": "iPhone", "category_id": cat1["id"]})
        client.post("/api/v1/products", json={"name": "Samsung", "category_id": cat1["id"]})
        client.post("/api/v1/products", json={"name": "T-Shirt", "category_id": cat2["id"]})
        
        # Filter by electronics category
        response = client.get(f"/api/v1/products?category_id={cat1['id']}")
        data = response.json()
        
        assert response.status_code == status.HTTP_200_OK
        assert data["pagination"]["total"] == 2
        assert all(p["category_id"] == cat1["id"] for p in data["products"])
    
    def test_list_products_search_and_filter(self, client):
        """Test product search with category filter."""
        cat1 = client.post("/api/v1/categories", json={"name": "Electronics"}).json()
        cat2 = client.post("/api/v1/categories", json={"name": "Apparel"}).json()
        
        client.post("/api/v1/products", json={"name": "iPhone Pro", "category_id": cat1["id"]})
        client.post("/api/v1/products", json={"name": "Pro T-Shirt", "category_id": cat2["id"]})
        
        # Search for "Pro" in Electronics only
        response = client.get(f"/api/v1/products?search=Pro&category_id={cat1['id']}")
        data = response.json()
        
        assert data["pagination"]["total"] == 1
        assert data["products"][0]["name"] == "iPhone Pro"


class TestGetProduct:
    """Tests for GET /api/v1/products/{id} endpoint."""
    
    def test_get_product_success(self, client, sample_product):
        """Test getting a product by ID."""
        product_id = sample_product["id"]
        response = client.get(f"/api/v1/products/{product_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == "iPhone 15"
        assert "category" in data
    
    def test_get_product_not_found(self, client):
        """Test getting non-existent product."""
        response = client.get("/api/v1/products/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestUpdateProduct:
    """Tests for PUT /api/v1/products/{id} endpoint."""
    
    def test_update_product_success(self, client, sample_product):
        """Test successful product update."""
        product_id = sample_product["id"]
        response = client.put(
            f"/api/v1/products/{product_id}",
            json={
                "name": "iPhone 15 Pro",
                "description": "Updated description",
                "is_active": False
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "iPhone 15 Pro"
        assert data["description"] == "Updated description"
        assert data["is_active"] is False
    
    def test_update_product_change_category(self, client, sample_product):
        """Test updating product category."""
        # Create a new category
        new_category = client.post(
            "/api/v1/categories",
            json={"name": "Mobile Devices"}
        ).json()
        
        product_id = sample_product["id"]
        response = client.put(
            f"/api/v1/products/{product_id}",
            json={"category_id": new_category["id"]}
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["category_id"] == new_category["id"]
    
    def test_update_product_invalid_category(self, client, sample_product):
        """Test updating product with non-existent category fails."""
        product_id = sample_product["id"]
        response = client.put(
            f"/api/v1/products/{product_id}",
            json={"category_id": 9999}
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_update_product_not_found(self, client):
        """Test updating non-existent product."""
        response = client.put(
            "/api/v1/products/9999",
            json={"name": "Updated"}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDeleteProduct:
    """Tests for DELETE /api/v1/products/{id} endpoint."""
    
    def test_delete_product_success(self, client, sample_product):
        """Test successful product deletion."""
        product_id = sample_product["id"]
        response = client.delete(f"/api/v1/products/{product_id}")
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]
        
        # Verify product is deleted
        get_response = client.get(f"/api/v1/products/{product_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_product_not_found(self, client):
        """Test deleting non-existent product."""
        response = client.delete("/api/v1/products/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_product_cascades_skus(self, client, sample_sku):
        """Test deleting product also deletes its SKUs."""
        product_id = sample_sku["product_id"]
        sku_id = sample_sku["id"]
        
        # Delete the product
        response = client.delete(f"/api/v1/products/{product_id}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify SKU is also deleted
        sku_response = client.get(f"/api/v1/skus/{sku_id}")
        assert sku_response.status_code == status.HTTP_404_NOT_FOUND

