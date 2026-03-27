from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.loan_application import LoanApplication


class ApplicationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, application: LoanApplication) -> LoanApplication:
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def get_by_id(self, application_id: int) -> LoanApplication | None:
        return self.db.get(LoanApplication, application_id)

    def get_all(
        self, skip: int = 0, limit: int = 10
    ) -> tuple[list[LoanApplication], int]:
        total = self.db.scalar(select(func.count()).select_from(LoanApplication))
        apps = self.db.scalars(
            select(LoanApplication).offset(skip).limit(limit)
        ).all()
        return list(apps), total

    def update(self, application: LoanApplication) -> LoanApplication:
        self.db.commit()
        self.db.refresh(application)
        return application
