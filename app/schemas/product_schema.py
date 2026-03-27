from pydantic import BaseModel, field_validator


class LoanProductCreate(BaseModel):
    product_name: str
    interest_rate: float
    max_amount: float
    tenure_months: int
    description: str | None = None

    @field_validator("interest_rate")
    @classmethod
    def rate_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Interest rate must be positive")
        return v

    @field_validator("max_amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Max amount must be positive")
        return v

    @field_validator("tenure_months")
    @classmethod
    def tenure_must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Tenure must be at least 1 month")
        return v


class LoanProductUpdate(BaseModel):
    product_name: str | None = None
    interest_rate: float | None = None
    max_amount: float | None = None
    tenure_months: int | None = None
    description: str | None = None


class LoanProductResponse(BaseModel):
    id: int
    product_name: str
    interest_rate: float
    max_amount: float
    tenure_months: int
    description: str | None

    model_config = {"from_attributes": True}


class LoanProductListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[LoanProductResponse]
