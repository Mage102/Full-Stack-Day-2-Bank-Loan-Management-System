from sqlalchemy import Column, Integer, Float, ForeignKey, Enum, DateTime, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class PaymentStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"


class Repayment(Base):
    __tablename__ = "repayments"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(
        Integer, ForeignKey("loan_applications.id"), nullable=False
    )
    amount_paid = Column(Float, nullable=False)
    payment_date = Column(Date, nullable=False)
    payment_status = Column(
        Enum(PaymentStatus), nullable=False, default=PaymentStatus.completed
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    loan_application = relationship("LoanApplication", back_populates="repayments")
