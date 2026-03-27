from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.repayment import Repayment


class RepaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, repayment: Repayment) -> Repayment:
        self.db.add(repayment)
        self.db.commit()
        self.db.refresh(repayment)
        return repayment

    def get_by_loan_id(self, loan_application_id: int) -> list[Repayment]:
        return list(
            self.db.scalars(
                select(Repayment).where(
                    Repayment.loan_application_id == loan_application_id
                )
            ).all()
        )

    def get_total_paid(self, loan_application_id: int) -> float:
        result = self.db.scalar(
            select(func.coalesce(func.sum(Repayment.amount_paid), 0.0)).where(
                Repayment.loan_application_id == loan_application_id
            )
        )
        return float(result or 0.0)
