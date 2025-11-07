"""
Base Pydantic schemas
"""

from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel, Field
from datetime import datetime

DataT = TypeVar("DataT")


class ResponseModel(BaseModel, Generic[DataT]):
    """Generic response model"""

    success: bool = True
    message: str = "Success"
    data: Optional[DataT] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operation completed successfully",
                "data": {},
                "timestamp": "2024-01-01T00:00:00",
            }
        }


class PaginatedResponse(BaseModel, Generic[DataT]):
    """Paginated response model"""

    items: List[DataT]
    total: int
    page: int = Field(ge=1, description="Current page number")
    page_size: int = Field(ge=1, le=100, description="Items per page")
    total_pages: int

    @staticmethod
    def create(
        items: List[DataT],
        total: int,
        page: int = 1,
        page_size: int = 20,
    ) -> "PaginatedResponse[DataT]":
        """Create a paginated response"""
        total_pages = (total + page_size - 1) // page_size
        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 100,
                "page": 1,
                "page_size": 20,
                "total_pages": 5,
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""

    error: dict = Field(..., description="Error details")

    class Config:
        json_schema_extra = {
            "example": {
                "error": {
                    "code": "ERROR_CODE",
                    "message": "Error message",
                    "timestamp": "2024-01-01T00:00:00",
                    "path": "/api/v1/endpoint",
                    "method": "GET",
                }
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""

    status: str = "healthy"
    environment: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: dict = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "environment": "production",
                "version": "2.0.0",
                "timestamp": "2024-01-01T00:00:00",
                "services": {
                    "database": "connected",
                    "redis": "connected",
                    "azure_openai": "configured",
                },
            }
        }
