import logging
from sqlalchemy.orm import Session

from app.models.loan_application import LoanApplication, LoanStatus
from app.models.user import UserRole
from app.repositories.application_repository import ApplicationRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository
from app.schemas.application_schema import (
    LoanApplicationCreate,
    LoanStatusUpdate,
    LoanApplicationResponse,
    LoanApplicationListResponse,
)
from app.exceptions.custom_exceptions import (
    NotFoundException,
    BusinessRuleException,
    UnauthorizedException,
)

logger = logging.getLogger("banking_lms")

# Valid status transitions
VALID_TRANSITIONS: dict[LoanStatus, list[LoanStatus]] = {
    LoanStatus.pending: [LoanStatus.approved, LoanStatus.rejected],
    LoanStatus.approved: [LoanStatus.disbursed],
    LoanStatus.disbursed: [LoanStatus.closed],
    LoanStatus.rejected: [],
    LoanStatus.closed: [],
}


class ApplicationService:
    def __init__(self, db: Session):
        self.repo = ApplicationRepository(db)
        self.product_repo = ProductRepository(db)
        self.user_repo = UserRepository(db)

    def create_application(self, data: LoanApplicationCreate) -> LoanApplicationResponse:
        # Validate customer exists
        customer = self.user_repo.get_by_id(data.user_id)
        if not customer:
            raise NotFoundException("User", data.user_id)

        # Validate product exists
        product = self.product_repo.get_by_id(data.product_id)
        if not product:
            raise NotFoundException("LoanProduct", data.product_id)

        # Business Rule: requested amount cannot exceed product max
        if data.requested_amount > product.max_amount:
            raise BusinessRuleException(
                f"Requested amount {data.requested_amount} exceeds product max amount {product.max_amount}"
            )

        application = LoanApplication(
            user_id=data.user_id,
            product_id=data.product_id,
            requested_amount=data.requested_amount,
            status=LoanStatus.pending,
        )
        created = self.repo.create(application)
        return LoanApplicationResponse.model_validate(created)

    def get_application(self, application_id: int) -> LoanApplicationResponse:
        app = self.repo.get_by_id(application_id)
        if not app:
            raise NotFoundException("LoanApplication", application_id)
        return LoanApplicationResponse.model_validate(app)

    def list_applications(self, skip: int, limit: int) -> LoanApplicationListResponse:
        apps, total = self.repo.get_all(skip, limit)
        return LoanApplicationListResponse(
            total=total,
            skip=skip,
            limit=limit,
            data=[LoanApplicationResponse.model_validate(a) for a in apps],
        )

    def update_status(
        self, application_id: int, data: LoanStatusUpdate
    ) -> LoanApplicationResponse:
        app = self.repo.get_by_id(application_id)
        if not app:
            raise NotFoundException("LoanApplication", application_id)

        # Business Rule: validate officer role for approve/reject
        if data.status in (LoanStatus.approved, LoanStatus.rejected):
            if not data.processed_by:
                raise BusinessRuleException(
                    "processed_by (officer ID) is required to approve or reject"
                )
            officer = self.user_repo.get_by_id(data.processed_by)
            if not officer:
                raise NotFoundException("User", data.processed_by)
            if officer.role != UserRole.loan_officer:
                raise UnauthorizedException(
                    f"User {data.processed_by} is not a loan_officer"
                )

        # Business Rule: validate status transition
        allowed = VALID_TRANSITIONS.get(app.status, [])
        if data.status not in allowed:
            raise BusinessRuleException(
                f"Cannot transition from '{app.status}' to '{data.status}'. "
                f"Allowed: {[s.value for s in allowed] or 'none'}"
            )

        # Business Rule: disbursement only if approved
        if data.status == LoanStatus.disbursed and app.status != LoanStatus.approved:
            raise BusinessRuleException("Loan can only be disbursed after approval")

        # Business Rule: approved_amount required when approving
        if data.status == LoanStatus.approved:
            if not data.approved_amount:
                raise BusinessRuleException("approved_amount is required when approving")
            product = self.product_repo.get_by_id(app.product_id)
            if data.approved_amount > product.max_amount:
                raise BusinessRuleException(
                    f"Approved amount {data.approved_amount} exceeds max {product.max_amount}"
                )
            app.approved_amount = data.approved_amount
            app.processed_by = data.processed_by
            logger.info(
                f"[AUDIT] Loan {application_id} APPROVED by officer {data.processed_by} "
                f"for amount {data.approved_amount}"
            )

        if data.status == LoanStatus.rejected:
            app.processed_by = data.processed_by
            logger.info(
                f"[AUDIT] Loan {application_id} REJECTED by officer {data.processed_by}"
            )

        app.status = data.status
        updated = self.repo.update(app)
        return LoanApplicationResponse.model_validate(updated)
