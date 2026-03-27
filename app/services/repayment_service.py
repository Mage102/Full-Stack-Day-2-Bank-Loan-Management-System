from sqlalchemy.orm import Session

from app.models.repayment import Repayment
from app.models.loan_application import LoanStatus
from app.repositories.repayment_repository import RepaymentRepository
from app.repositories.application_repository import ApplicationRepository
from app.schemas.repayment_schema import RepaymentCreate, RepaymentResponse, RepaymentListResponse
from app.exceptions.custom_exceptions import NotFoundException, BusinessRuleException


class RepaymentService:
    def __init__(self, db: Session):
        self.repo = RepaymentRepository(db)
        self.app_repo = ApplicationRepository(db)

    def add_repayment(self, data: RepaymentCreate) -> RepaymentResponse:
        # Validate loan application exists
        loan = self.app_repo.get_by_id(data.loan_application_id)
        if not loan:
            raise NotFoundException("LoanApplication", data.loan_application_id)

        # Business Rule: repayment only allowed on disbursed loans
        if loan.status not in (LoanStatus.disbursed,):
            raise BusinessRuleException(
                f"Repayments can only be made on disbursed loans. Current status: '{loan.status}'"
            )

        # Business Rule: amount must not exceed outstanding balance
        total_paid = self.repo.get_total_paid(data.loan_application_id)
        outstanding = (loan.approved_amount or 0.0) - total_paid

        if data.amount_paid > outstanding:
            raise BusinessRuleException(
                f"Amount {data.amount_paid} exceeds outstanding balance {outstanding:.2f}"
            )

        repayment = Repayment(
            loan_application_id=data.loan_application_id,
            amount_paid=data.amount_paid,
            payment_date=data.payment_date,
            payment_status=data.payment_status,
        )
        created = self.repo.create(repayment)

        # Business Rule: auto-close loan when fully repaid
        new_total_paid = total_paid + data.amount_paid
        if abs(new_total_paid - (loan.approved_amount or 0.0)) < 0.01:
            loan.status = LoanStatus.closed
            self.app_repo.update(loan)

        return RepaymentResponse.model_validate(created)

    def get_repayments(self, loan_application_id: int) -> RepaymentListResponse:
        loan = self.app_repo.get_by_id(loan_application_id)
        if not loan:
            raise NotFoundException("LoanApplication", loan_application_id)

        repayments = self.repo.get_by_loan_id(loan_application_id)
        total_paid = self.repo.get_total_paid(loan_application_id)

        return RepaymentListResponse(
            total_paid=total_paid,
            repayments=[RepaymentResponse.model_validate(r) for r in repayments],
        )
