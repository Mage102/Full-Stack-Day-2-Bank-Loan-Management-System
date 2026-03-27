from pydantic import BaseModel, field_validator
from datetime import datetime
from app.models.loan_application import LoanStatus


class LoanApplicationCreate(BaseModel):
    user_id: int
    product_id: int
    requested_amount: float

    @field_validator("requested_amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Requested amount must be positive")
        return v


class LoanStatusUpdate(BaseModel):
    status: LoanStatus
    approved_amount: float | None = None
    processed_by: int | None = None


class LoanApplicationResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    requested_amount: float
    approved_amount: float | None
    status: LoanStatus
    processed_by: int | None
    created_at: datetime | None

    model_config = {"from_attributes": True}


class LoanApplicationListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[LoanApplicationResponse]
