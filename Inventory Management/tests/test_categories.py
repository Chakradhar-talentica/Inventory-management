"""
Tests for Category API endpoints.
"""

import pytest
from fastapi import status


class TestCreateCategory:
    """Tests for POST /api/v1/categories endpoint."""
    
    def test_create_category_success(self, client):
        """Test successful category creation."""
        response = client.post(
            "/api/v1/categories",
            json={"name": "Electronics", "description": "Electronic devices"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Electronics"
        assert data["description"] == "Electronic devices"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_category_without_description(self, client):
        """Test category creation without description."""
        response = client.post(
            "/api/v1/categories",
            json={"name": "Apparel"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Apparel"
        assert data["description"] is None
    
    def test_create_category_duplicate_name(self, client, sample_category):
        """Test creating category with duplicate name fails."""
        response = client.post(
            "/api/v1/categories",
            json={"name": "Electronics", "description": "Duplicate"}
        )
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "already exists" in response.json()["message"]
    
    def test_create_category_empty_name(self, client):
        """Test creating category with empty name fails."""
        response = client.post(
            "/api/v1/categories",
            json={"name": "   ", "description": "Test"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_category_name_too_long(self, client):
        """Test creating category with name exceeding max length."""
        response = client.post(
            "/api/v1/categories",
            json={"name": "A" * 101}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestGetCategories:
    """Tests for GET /api/v1/categories endpoint."""
    
    def test_list_categories_empty(self, client):
        """Test listing categories when none exist."""
        response = client.get("/api/v1/categories")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["categories"] == []
        assert data["total"] == 0
    
    def test_list_categories(self, client, sample_category):
        """Test listing categories."""
        response = client.get("/api/v1/categories")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["categories"]) == 1
        assert data["total"] == 1
        assert data["categories"][0]["name"] == "Electronics"
    
    def test_list_multiple_categories(self, client):
        """Test listing multiple categories."""
        # Create multiple categories
        client.post("/api/v1/categories", json={"name": "Electronics"})
        client.post("/api/v1/categories", json={"name": "Apparel"})
        client.post("/api/v1/categories", json={"name": "Books"})
        
        response = client.get("/api/v1/categories")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 3


class TestGetCategory:
    """Tests for GET /api/v1/categories/{id} endpoint."""
    
    def test_get_category_success(self, client, sample_category):
        """Test getting a category by ID."""
        category_id = sample_category["id"]
        response = client.get(f"/api/v1/categories/{category_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == category_id
        assert data["name"] == "Electronics"
    
    def test_get_category_not_found(self, client):
        """Test getting non-existent category."""
        response = client.get("/api/v1/categories/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["message"]


class TestUpdateCategory:
    """Tests for PUT /api/v1/categories/{id} endpoint."""
    
    def test_update_category_success(self, client, sample_category):
        """Test successful category update."""
        category_id = sample_category["id"]
        response = client.put(
            f"/api/v1/categories/{category_id}",
            json={"name": "Electronics & Gadgets", "description": "Updated description"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Electronics & Gadgets"
        assert data["description"] == "Updated description"
    
    def test_update_category_partial(self, client, sample_category):
        """Test partial category update."""
        category_id = sample_category["id"]
        response = client.put(
            f"/api/v1/categories/{category_id}",
            json={"description": "New description only"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Electronics"  # Unchanged
        assert data["description"] == "New description only"
    
    def test_update_category_not_found(self, client):
        """Test updating non-existent category."""
        response = client.put(
            "/api/v1/categories/9999",
            json={"name": "Updated"}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_category_duplicate_name(self, client, sample_category):
        """Test updating category with duplicate name fails."""
        # Create another category
        client.post("/api/v1/categories", json={"name": "Apparel"})
        
        # Try to update first category with second category's name
        category_id = sample_category["id"]
        response = client.put(
            f"/api/v1/categories/{category_id}",
            json={"name": "Apparel"}
        )
        
        assert response.status_code == status.HTTP_409_CONFLICT


class TestDeleteCategory:
    """Tests for DELETE /api/v1/categories/{id} endpoint."""
    
    def test_delete_category_success(self, client, sample_category):
        """Test successful category deletion."""
        category_id = sample_category["id"]
        response = client.delete(f"/api/v1/categories/{category_id}")
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]
        
        # Verify category is deleted
        get_response = client.get(f"/api/v1/categories/{category_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_category_not_found(self, client):
        """Test deleting non-existent category."""
        response = client.delete("/api/v1/categories/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_category_with_products(self, client, sample_product):
        """Test deleting category with products fails."""
        category_id = sample_product["category_id"]
        response = client.delete(f"/api/v1/categories/{category_id}")
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "associated product" in response.json()["message"]

