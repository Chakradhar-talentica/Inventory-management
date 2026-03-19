# E-commerce Inventory Management Service

A production-grade REST API for managing e-commerce inventory including categories, products, and SKUs (Stock Keeping Units).

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)

## Overview

This service provides a complete backend solution for managing e-commerce inventory. It supports:
- **Categories**: Group products into logical categories (e.g., Electronics, Apparel)
- **Products**: General product concepts that belong to categories
- **SKUs**: Sellable variants of products with specific attributes (e.g., iPhone 15 - 128GB - Black)

### Entity Relationships

```
Category (1) ──────< Product (1) ──────< SKU (Many)
```

- A **Product** belongs to one **Category**
- A **Product** can have many **SKUs**
- A **SKU** belongs to one **Product**

## Features

- ✅ Full CRUD operations for Categories, Products, and SKUs
- ✅ Product search by name (case-insensitive)
- ✅ Product filtering by category
- ✅ Pagination support for product listings
- ✅ Comprehensive input validation
- ✅ Proper error handling with meaningful messages
- ✅ Auto-generated API documentation (Swagger/ReDoc)
- ✅ Unit tests with coverage reporting
- ✅ Production-grade code structure

## Tech Stack

- **Framework**: FastAPI (Python)
- **Database**: SQLite (development) / PostgreSQL (production-ready)
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic v2
- **Testing**: pytest with pytest-cov
- **API Documentation**: OpenAPI (Swagger UI & ReDoc)

## Getting Started

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Inventory Management"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On macOS/Linux
   # OR
   .venv\Scripts\activate     # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional)**
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=sqlite:///./inventory.db
   DEBUG=false
   ```

### Running the Application

**Development mode (with auto-reload):**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Production mode:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Testing

**Run all tests:**
```bash
pytest
```

**Run tests with coverage report:**
```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

**View HTML coverage report:**
Open `htmlcov/index.html` in your browser.

**Run specific test file:**
```bash
pytest tests/test_categories.py -v
```

## Project Structure

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed project structure documentation.

## API Endpoints

### Health Check

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |

### Categories

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/categories` | Create a new category |
| GET | `/api/v1/categories` | List all categories |
| GET | `/api/v1/categories/{id}` | Get category by ID |
| PUT | `/api/v1/categories/{id}` | Update category |
| DELETE | `/api/v1/categories/{id}` | Delete category |

### Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/products` | Create a new product |
| GET | `/api/v1/products` | List products (with search, filter, pagination) |
| GET | `/api/v1/products/{id}` | Get product by ID |
| PUT | `/api/v1/products/{id}` | Update product |
| DELETE | `/api/v1/products/{id}` | Delete product |

**Query Parameters for GET /api/v1/products:**
- `search`: Search by product name (optional)
- `category_id`: Filter by category (optional)
- `page`: Page number, default 1 (optional)
- `page_size`: Items per page, default 10, max 100 (optional)

### SKUs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/products/{product_id}/skus` | Add SKU to product |
| GET | `/api/v1/products/{product_id}/skus` | Get all SKUs for a product |
| GET | `/api/v1/skus/{id}` | Get SKU by ID |
| PUT | `/api/v1/skus/{id}` | Update SKU |
| DELETE | `/api/v1/skus/{id}` | Delete SKU |

## Example API Usage

### Create a Category
```bash
curl -X POST "http://localhost:8000/api/v1/categories" \
  -H "Content-Type: application/json" \
  -d '{"name": "Electronics", "description": "Electronic devices and gadgets"}'
```

### Create a Product
```bash
curl -X POST "http://localhost:8000/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15",
    "description": "Latest Apple smartphone",
    "brand": "Apple",
    "category_id": 1
  }'
```

### Create a SKU
```bash
curl -X POST "http://localhost:8000/api/v1/products/1/skus" \
  -H "Content-Type: application/json" \
  -d '{
    "sku_code": "IPHONE15-128GB-BLK",
    "name": "iPhone 15 - 128GB - Black",
    "price": 999.99,
    "quantity": 100,
    "attributes": {"color": "Black", "storage": "128GB"}
  }'
```

### Search Products with Pagination
```bash
curl "http://localhost:8000/api/v1/products?search=iPhone&page=1&page_size=10"
```

## License

This project is created for educational/assessment purposes.

