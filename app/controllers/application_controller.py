from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.application_service import ApplicationService
from app.schemas.application_schema import (
    LoanApplicationCreate,
    LoanStatusUpdate,
    LoanApplicationResponse,
    LoanApplicationListResponse,
)

router = APIRouter(prefix="/loan-applications", tags=["Loan Applications"])


def get_application_service(db: Session = Depends(get_db)) -> ApplicationService:
    return ApplicationService(db)


@router.post("", response_model=LoanApplicationResponse, status_code=201)
def create_application(
    data: LoanApplicationCreate,
    service: ApplicationService = Depends(get_application_service),
):
    return service.create_application(data)


@router.get("", response_model=LoanApplicationListResponse)
def list_applications(
    skip: int = 0,
    limit: int = 10,
    service: ApplicationService = Depends(get_application_service),
):
    return service.list_applications(skip, limit)


@router.get("/{application_id}", response_model=LoanApplicationResponse)
def get_application(
    application_id: int,
    service: ApplicationService = Depends(get_application_service),
):
    return service.get_application(application_id)


@router.put("/{application_id}/status", response_model=LoanApplicationResponse)
def update_application_status(
    application_id: int,
    data: LoanStatusUpdate,
    service: ApplicationService = Depends(get_application_service),
):
    return service.update_status(application_id, data)
