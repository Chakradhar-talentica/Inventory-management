"""
Tests for SKU API endpoints.
"""

import pytest
from fastapi import status


class TestCreateSKU:
    """Tests for POST /api/v1/products/{product_id}/skus endpoint."""
    
    def test_create_sku_success(self, client, sample_product):
        """Test successful SKU creation."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "IPHONE15-256GB-WHT",
                "name": "iPhone 15 - 256GB - White",
                "price": 1099.99,
                "quantity": 50,
                "attributes": {"color": "White", "storage": "256GB"},
                "is_active": True
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["sku_code"] == "IPHONE15-256GB-WHT"
        assert data["name"] == "iPhone 15 - 256GB - White"
        assert float(data["price"]) == 1099.99
        assert data["quantity"] == 50
        assert data["attributes"]["color"] == "White"
        assert data["product_id"] == sample_product["id"]
        assert "product" in data
    
    def test_create_sku_minimal(self, client, sample_product):
        """Test SKU creation with minimal required fields."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "TEST-SKU-001",
                "name": "Test SKU",
                "price": 10.00,
                "quantity": 0
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["attributes"] is None
        assert data["is_active"] is True  # Default value
    
    def test_create_sku_invalid_product(self, client):
        """Test creating SKU for non-existent product fails."""
        response = client.post(
            "/api/v1/products/9999/skus",
            json={
                "sku_code": "TEST-SKU",
                "name": "Test SKU",
                "price": 10.00,
                "quantity": 0
            }
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_create_sku_duplicate_code(self, client, sample_sku, sample_product):
        """Test creating SKU with duplicate code fails."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": sample_sku["sku_code"],
                "name": "Duplicate SKU",
                "price": 100.00,
                "quantity": 10
            }
        )
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "already exists" in response.json()["message"]
    
    def test_create_sku_invalid_price(self, client, sample_product):
        """Test creating SKU with invalid price fails."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "TEST-SKU",
                "name": "Test SKU",
                "price": 0,
                "quantity": 10
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_sku_negative_quantity(self, client, sample_product):
        """Test creating SKU with negative quantity fails."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "TEST-SKU",
                "name": "Test SKU",
                "price": 10.00,
                "quantity": -5
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_sku_invalid_code_format(self, client, sample_product):
        """Test creating SKU with invalid code format fails."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "invalid code with spaces!",
                "name": "Test SKU",
                "price": 10.00,
                "quantity": 10
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_sku_code_uppercase_conversion(self, client, sample_product):
        """Test that SKU code is converted to uppercase."""
        response = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "lowercase-sku-code",
                "name": "Test SKU",
                "price": 10.00,
                "quantity": 10
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["sku_code"] == "LOWERCASE-SKU-CODE"


class TestGetSKUs:
    """Tests for GET /api/v1/products/{product_id}/skus endpoint."""
    
    def test_list_skus_empty(self, client, sample_product):
        """Test listing SKUs when none exist."""
        response = client.get(f"/api/v1/products/{sample_product['id']}/skus")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["skus"] == []
        assert data["total"] == 0
        assert data["product_id"] == sample_product["id"]
    
    def test_list_skus(self, client, sample_sku):
        """Test listing SKUs for a product."""
        product_id = sample_sku["product_id"]
        response = client.get(f"/api/v1/products/{product_id}/skus")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["skus"]) == 1
        assert data["total"] == 1
        assert data["skus"][0]["sku_code"] == sample_sku["sku_code"]
    
    def test_list_skus_multiple(self, client, sample_product):
        """Test listing multiple SKUs for a product."""
        # Create multiple SKUs
        for i in range(3):
            client.post(
                f"/api/v1/products/{sample_product['id']}/skus",
                json={
                    "sku_code": f"SKU-{i:03d}",
                    "name": f"SKU Variant {i}",
                    "price": 10.00 + i,
                    "quantity": 10 * i
                }
            )
        
        response = client.get(f"/api/v1/products/{sample_product['id']}/skus")
        data = response.json()
        
        assert response.status_code == status.HTTP_200_OK
        assert data["total"] == 3
    
    def test_list_skus_invalid_product(self, client):
        """Test listing SKUs for non-existent product fails."""
        response = client.get("/api/v1/products/9999/skus")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestGetSKU:
    """Tests for GET /api/v1/skus/{id} endpoint."""
    
    def test_get_sku_success(self, client, sample_sku):
        """Test getting a SKU by ID."""
        sku_id = sample_sku["id"]
        response = client.get(f"/api/v1/skus/{sku_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == sku_id
        assert data["sku_code"] == sample_sku["sku_code"]
        assert "product" in data
    
    def test_get_sku_not_found(self, client):
        """Test getting non-existent SKU."""
        response = client.get("/api/v1/skus/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestUpdateSKU:
    """Tests for PUT /api/v1/skus/{id} endpoint."""
    
    def test_update_sku_success(self, client, sample_sku):
        """Test successful SKU update."""
        sku_id = sample_sku["id"]
        response = client.put(
            f"/api/v1/skus/{sku_id}",
            json={
                "price": 899.99,
                "quantity": 200,
                "is_active": False
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert float(data["price"]) == 899.99
        assert data["quantity"] == 200
        assert data["is_active"] is False
    
    def test_update_sku_code(self, client, sample_sku):
        """Test updating SKU code."""
        sku_id = sample_sku["id"]
        response = client.put(
            f"/api/v1/skus/{sku_id}",
            json={"sku_code": "NEW-SKU-CODE"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["sku_code"] == "NEW-SKU-CODE"
    
    def test_update_sku_duplicate_code(self, client, sample_sku, sample_product):
        """Test updating SKU with duplicate code fails."""
        # Create another SKU
        other_sku = client.post(
            f"/api/v1/products/{sample_product['id']}/skus",
            json={
                "sku_code": "OTHER-SKU",
                "name": "Other SKU",
                "price": 50.00,
                "quantity": 10
            }
        ).json()
        
        # Try to update with existing code
        response = client.put(
            f"/api/v1/skus/{other_sku['id']}",
            json={"sku_code": sample_sku["sku_code"]}
        )
        
        assert response.status_code == status.HTTP_409_CONFLICT
    
    def test_update_sku_not_found(self, client):
        """Test updating non-existent SKU."""
        response = client.put(
            "/api/v1/skus/9999",
            json={"quantity": 100}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_sku_attributes(self, client, sample_sku):
        """Test updating SKU attributes."""
        sku_id = sample_sku["id"]
        response = client.put(
            f"/api/v1/skus/{sku_id}",
            json={
                "attributes": {
                    "color": "Red",
                    "storage": "512GB",
                    "material": "Titanium"
                }
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["attributes"]["color"] == "Red"
        assert data["attributes"]["storage"] == "512GB"
        assert data["attributes"]["material"] == "Titanium"


class TestDeleteSKU:
    """Tests for DELETE /api/v1/skus/{id} endpoint."""
    
    def test_delete_sku_success(self, client, sample_sku):
        """Test successful SKU deletion."""
        sku_id = sample_sku["id"]
        response = client.delete(f"/api/v1/skus/{sku_id}")
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]
        
        # Verify SKU is deleted
        get_response = client.get(f"/api/v1/skus/{sku_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_sku_not_found(self, client):
        """Test deleting non-existent SKU."""
        response = client.delete("/api/v1/skus/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

