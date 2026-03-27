from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.product_service import ProductService
from app.schemas.product_schema import (
    LoanProductCreate,
    LoanProductUpdate,
    LoanProductResponse,
    LoanProductListResponse,
)

router = APIRouter(prefix="/loan-products", tags=["Loan Products"])


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(db)


@router.post("", response_model=LoanProductResponse, status_code=201)
def create_product(
    data: LoanProductCreate,
    service: ProductService = Depends(get_product_service),
):
    return service.create_product(data)


@router.get("", response_model=LoanProductListResponse)
def list_products(
    skip: int = 0,
    limit: int = 10,
    service: ProductService = Depends(get_product_service),
):
    return service.list_products(skip, limit)


@router.get("/{product_id}", response_model=LoanProductResponse)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    return service.get_product(product_id)


@router.put("/{product_id}", response_model=LoanProductResponse)
def update_product(
    product_id: int,
    data: LoanProductUpdate,
    service: ProductService = Depends(get_product_service),
):
    return service.update_product(product_id, data)


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    return service.delete_product(product_id)
