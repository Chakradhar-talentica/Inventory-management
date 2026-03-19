# Project Structure

This document describes the directory structure and organization of the E-commerce Inventory Management Service.

```
Inventory Management/
├── app/                          # Main application package
│   ├── __init__.py              # Package initialization with version info
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Application configuration and settings
│   ├── database.py              # Database connection and session management
│   │
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── __init__.py         # Models package exports
│   │   ├── category.py         # Category model definition
│   │   ├── product.py          # Product model definition
│   │   └── sku.py              # SKU model definition
│   │
│   ├── schemas/                 # Pydantic schemas for validation
│   │   ├── __init__.py         # Schemas package exports
│   │   ├── common.py           # Common/shared schemas (pagination, messages)
│   │   ├── category.py         # Category request/response schemas
│   │   ├── product.py          # Product request/response schemas
│   │   └── sku.py              # SKU request/response schemas
│   │
│   ├── services/                # Business logic layer
│   │   ├── __init__.py         # Services package exports
│   │   ├── category_service.py # Category business logic
│   │   ├── product_service.py  # Product business logic
│   │   └── sku_service.py      # SKU business logic
│   │
│   ├── routers/                 # API route handlers
│   │   ├── __init__.py         # Routers package exports
│   │   ├── categories.py       # Category API endpoints
│   │   ├── products.py         # Product API endpoints
│   │   └── skus.py             # SKU API endpoints
│   │
│   └── exceptions/              # Custom exceptions and handlers
│       ├── __init__.py         # Exceptions package exports
│       └── handlers.py         # Exception classes and handlers
│
├── tests/                       # Test suite
│   ├── __init__.py             # Tests package initialization
│   ├── conftest.py             # Pytest fixtures and configuration
│   ├── test_categories.py      # Category API tests
│   ├── test_products.py        # Product API tests
│   └── test_skus.py            # SKU API tests
│
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Pytest configuration
├── README.md                    # Project documentation
├── PROJECT_STRUCTURE.md         # This file
└── CHAT_HISTORY.md             # Chat history export (to be added)
```

## Directory Descriptions

### `/app`
The main application package containing all source code.

#### `/app/models`
SQLAlchemy ORM model definitions representing database tables:
- **category.py**: Category table with id, name, description, timestamps
- **product.py**: Product table with foreign key to category
- **sku.py**: SKU table with foreign key to product, includes price, quantity, attributes

#### `/app/schemas`
Pydantic models for request/response validation:
- **common.py**: Shared schemas like MessageResponse, PaginationParams, PaginationMeta
- **category.py**: CategoryCreate, CategoryUpdate, CategoryResponse, CategoryListResponse
- **product.py**: ProductCreate, ProductUpdate, ProductResponse, PaginatedProductResponse
- **sku.py**: SKUCreate, SKUUpdate, SKUResponse, SKUListResponse

#### `/app/services`
Business logic layer that handles:
- CRUD operations
- Data validation
- Relationship enforcement
- Error handling

#### `/app/routers`
FastAPI route handlers (controllers):
- Define API endpoints
- Handle HTTP requests/responses
- Delegate to service layer

#### `/app/exceptions`
Custom exception handling:
- AppException (base class)
- NotFoundException
- ConflictException
- ValidationException
- Global exception handlers

### `/tests`
Test suite using pytest:
- **conftest.py**: Fixtures for test database, client, sample data
- **test_categories.py**: Category endpoint tests
- **test_products.py**: Product endpoint tests (including search, filter, pagination)
- **test_skus.py**: SKU endpoint tests

## Design Patterns Used

1. **Repository/Service Pattern**: Business logic separated into service classes
2. **Dependency Injection**: FastAPI's Depends() for database sessions
3. **DTO Pattern**: Pydantic schemas for data transfer objects
4. **Exception Hierarchy**: Custom exceptions for different error types

## Code Organization Principles

- **Separation of Concerns**: Each layer has a specific responsibility
- **Single Responsibility**: Each module handles one aspect of the application
- **DRY (Don't Repeat Yourself)**: Common code extracted to shared modules
- **Clean Architecture**: Dependencies flow inward (routers → services → models)

