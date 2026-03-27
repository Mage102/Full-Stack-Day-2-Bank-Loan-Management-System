
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import date
from app.core.database import SessionLocal, engine, Base
import app.models  

from app.models.user import User, UserRole
from app.models.loan_product import LoanProduct
from app.models.loan_application import LoanApplication, LoanStatus
from app.models.repayment import Repayment, PaymentStatus
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    print("Seeding database...")

    admin = User(
        name="Alice Admin",
        email="alice@bank.com",
        role=UserRole.admin,
        hashed_password=pwd_context.hash("admin123"),
    )
    officer = User(
        name="Bob Officer",
        email="bob@bank.com",
        role=UserRole.loan_officer,
        hashed_password=pwd_context.hash("officer123"),
    )
    customer1 = User(
        name="Charlie Customer",
        email="charlie@email.com",
        role=UserRole.customer,
        hashed_password=pwd_context.hash("cust123"),
    )
    customer2 = User(
        name="Diana Doe",
        email="diana@email.com",
        role=UserRole.customer,
        hashed_password=pwd_context.hash("cust123"),
    )
    db.add_all([admin, officer, customer1, customer2])
    db.flush()

    home_loan = LoanProduct(
        product_name="Home Loan",
        interest_rate=8.5,
        max_amount=5_000_000,
        tenure_months=240,
        description="Long-term home purchase financing",
    )
    personal_loan = LoanProduct(
        product_name="Personal Loan",
        interest_rate=12.0,
        max_amount=500_000,
        tenure_months=60,
        description="Flexible personal finance",
    )
    car_loan = LoanProduct(
        product_name="Car Loan",
        interest_rate=9.75,
        max_amount=1_500_000,
        tenure_months=84,
        description="Vehicle purchase loan",
    )
    db.add_all([home_loan, personal_loan, car_loan])
    db.flush()

    app1 = LoanApplication(
        user_id=customer1.id,
        product_id=personal_loan.id,
        requested_amount=200_000,
        approved_amount=200_000,
        status=LoanStatus.disbursed,
        processed_by=officer.id,
    )
    app2 = LoanApplication(
        user_id=customer2.id,
        product_id=home_loan.id,
        requested_amount=3_500_000,
        status=LoanStatus.pending,
    )
    app3 = LoanApplication(
        user_id=customer1.id,
        product_id=car_loan.id,
        requested_amount=800_000,
        approved_amount=750_000,
        status=LoanStatus.approved,
        processed_by=officer.id,
    )
    db.add_all([app1, app2, app3])
    db.flush()

    r1 = Repayment(
        loan_application_id=app1.id,
        amount_paid=50_000,
        payment_date=date(2025, 2, 1),
        payment_status=PaymentStatus.completed,
    )
    r2 = Repayment(
        loan_application_id=app1.id,
        amount_paid=50_000,
        payment_date=date(2025, 3, 1),
        payment_status=PaymentStatus.completed,
    )
    db.add_all([r1, r2])

    db.commit()
    print("Seed complete")
    print(f"   Users     : {admin.id}, {officer.id}, {customer1.id}, {customer2.id}")
    print(f"   Products  : {home_loan.id}, {personal_loan.id}, {car_loan.id}")
    print(f"   Loans     : {app1.id} (disbursed), {app2.id} (pending), {app3.id} (approved)")
    print(f"   Repayments: {r1.id}, {r2.id}")

except Exception as e:
    db.rollback()
    print(f"Seed failed: {e}")
    raise
finally:
    db.close()
