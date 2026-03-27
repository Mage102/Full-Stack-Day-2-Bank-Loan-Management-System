from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.repayment_service import RepaymentService
from app.schemas.repayment_schema import (
    RepaymentCreate,
    RepaymentResponse,
    RepaymentListResponse,
)

router = APIRouter(tags=["Repayments"])


def get_repayment_service(db: Session = Depends(get_db)) -> RepaymentService:
    return RepaymentService(db)


@router.post("/repayments", response_model=RepaymentResponse, status_code=201)
def add_repayment(
    data: RepaymentCreate,
    service: RepaymentService = Depends(get_repayment_service),
):
    return service.add_repayment(data)


@router.get(
    "/loan-applications/{loan_application_id}/repayments",
    response_model=RepaymentListResponse,
)
def get_repayments(
    loan_application_id: int,
    service: RepaymentService = Depends(get_repayment_service),
):
    return service.get_repayments(loan_application_id)
