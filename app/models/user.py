from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    loan_officer = "loan_officer"
    customer = "customer"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.customer)
    hashed_password = Column(String(255), nullable=False)

    loan_applications = relationship(
        "LoanApplication",
        foreign_keys="LoanApplication.user_id",
        back_populates="customer",
    )
    processed_applications = relationship(
        "LoanApplication",
        foreign_keys="LoanApplication.processed_by",
        back_populates="loan_officer",
    )
