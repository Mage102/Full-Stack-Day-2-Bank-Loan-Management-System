from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.loan_product import LoanProduct


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, product: LoanProduct) -> LoanProduct:
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def get_by_id(self, product_id: int) -> LoanProduct | None:
        return self.db.get(LoanProduct, product_id)

    def get_all(self, skip: int = 0, limit: int = 10) -> tuple[list[LoanProduct], int]:
        total = self.db.scalar(select(func.count()).select_from(LoanProduct))
        products = self.db.scalars(
            select(LoanProduct).offset(skip).limit(limit)
        ).all()
        return list(products), total

    def update(self, product: LoanProduct) -> LoanProduct:
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: LoanProduct) -> None:
        self.db.delete(product)
        self.db.commit()
