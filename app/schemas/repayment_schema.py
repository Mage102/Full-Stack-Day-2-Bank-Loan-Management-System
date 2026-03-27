from pydantic import BaseModel, field_validator
from datetime import date, datetime
from app.models.repayment import PaymentStatus


class RepaymentCreate(BaseModel):
    loan_application_id: int
    amount_paid: float
    payment_date: date
    payment_status: PaymentStatus = PaymentStatus.completed

    @field_validator("amount_paid")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Amount paid must be positive")
        return v


class RepaymentResponse(BaseModel):
    id: int
    loan_application_id: int
    amount_paid: float
    payment_date: date
    payment_status: PaymentStatus
    created_at: datetime | None

    model_config = {"from_attributes": True}


class RepaymentListResponse(BaseModel):
    total_paid: float
    repayments: list[RepaymentResponse]
