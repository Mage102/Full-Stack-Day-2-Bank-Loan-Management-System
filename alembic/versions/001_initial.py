"""Initial migration - create all tables

Revision ID: 001_initial
Revises: 
Create Date: 2025-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── users ────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(150), nullable=False, unique=True),
        sa.Column(
            "role",
            sa.Enum("admin", "loan_officer", "customer", name="userrole"),
            nullable=False,
        ),
        sa.Column("hashed_password", sa.String(255), nullable=False),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # ── loan_products ────────────────────────────────────────────
    op.create_table(
        "loan_products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("product_name", sa.String(100), nullable=False),
        sa.Column("interest_rate", sa.Float(), nullable=False),
        sa.Column("max_amount", sa.Float(), nullable=False),
        sa.Column("tenure_months", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
    )
    op.create_index("ix_loan_products_id", "loan_products", ["id"])

    # ── loan_applications ────────────────────────────────────────
    op.create_table(
        "loan_applications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "product_id",
            sa.Integer(),
            sa.ForeignKey("loan_products.id"),
            nullable=False,
        ),
        sa.Column("requested_amount", sa.Float(), nullable=False),
        sa.Column("approved_amount", sa.Float(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "approved", "rejected", "disbursed", "closed",
                name="loanstatus",
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "processed_by",
            sa.Integer(),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_loan_applications_id", "loan_applications", ["id"])

    # ── repayments ───────────────────────────────────────────────
    op.create_table(
        "repayments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "loan_application_id",
            sa.Integer(),
            sa.ForeignKey("loan_applications.id"),
            nullable=False,
        ),
        sa.Column("amount_paid", sa.Float(), nullable=False),
        sa.Column("payment_date", sa.Date(), nullable=False),
        sa.Column(
            "payment_status",
            sa.Enum("pending", "completed", name="paymentstatus"),
            nullable=False,
            server_default="completed",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_repayments_id", "repayments", ["id"])


def downgrade() -> None:
    op.drop_table("repayments")
    op.drop_table("loan_applications")
    op.drop_table("loan_products")
    op.drop_table("users")
