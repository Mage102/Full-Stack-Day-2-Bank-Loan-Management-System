from sqlalchemy.orm import Session

from app.models.loan_product import LoanProduct
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import (
    LoanProductCreate,
    LoanProductUpdate,
    LoanProductResponse,
    LoanProductListResponse,
)
from app.exceptions.custom_exceptions import NotFoundException


class ProductService:
    def __init__(self, db: Session):
        self.repo = ProductRepository(db)

    def create_product(self, data: LoanProductCreate) -> LoanProductResponse:
        product = LoanProduct(**data.model_dump())
        created = self.repo.create(product)
        return LoanProductResponse.model_validate(created)

    def get_product(self, product_id: int) -> LoanProductResponse:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("LoanProduct", product_id)
        return LoanProductResponse.model_validate(product)

    def list_products(self, skip: int, limit: int) -> LoanProductListResponse:
        products, total = self.repo.get_all(skip, limit)
        return LoanProductListResponse(
            total=total,
            skip=skip,
            limit=limit,
            data=[LoanProductResponse.model_validate(p) for p in products],
        )

    def update_product(self, product_id: int, data: LoanProductUpdate) -> LoanProductResponse:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("LoanProduct", product_id)

        for field, value in data.model_dump(exclude_none=True).items():
            setattr(product, field, value)

        updated = self.repo.update(product)
        return LoanProductResponse.model_validate(updated)

    def delete_product(self, product_id: int) -> dict:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("LoanProduct", product_id)
        self.repo.delete(product)
        return {"message": f"LoanProduct {product_id} deleted successfully"}
