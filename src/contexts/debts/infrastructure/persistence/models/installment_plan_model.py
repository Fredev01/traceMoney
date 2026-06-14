from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.infrastructure.database import Base


class MonthlyPaymentModel(Base):
    __tablename__ = "monthly_payments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    plan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("installment_plans.id"), nullable=False
    )
    month_number: Mapped[int] = mapped_column(Integer, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDIENTE")
    paid_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    paid_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)


class InstallmentPlanModel(Base):
    __tablename__ = "installment_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    credit_card_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("credit_cards.id"), nullable=False
    )
    concept: Mapped[str] = mapped_column(String(300), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    num_installments: Mapped[int] = mapped_column(Integer, nullable=False)
    interest_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVO")

    payments: Mapped[list[MonthlyPaymentModel]] = relationship(
        "MonthlyPaymentModel",
        foreign_keys=[MonthlyPaymentModel.plan_id],
        lazy="selectin",
        cascade="all, delete-orphan",
    )
