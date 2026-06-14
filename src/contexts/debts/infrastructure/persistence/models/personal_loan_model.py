from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.infrastructure.database import Base


class LoanPaymentModel(Base):
    __tablename__ = "loan_payments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    loan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("personal_loans.id"), nullable=False
    )
    month_number: Mapped[int] = mapped_column(Integer, nullable=False)
    cuota: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    interes: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    abono_capital: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    saldo_final: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDIENTE")
    paid_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    paid_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)


class PersonalLoanModel(Base):
    __tablename__ = "personal_loans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    card_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("credit_cards.id"), nullable=False
    )
    concept: Mapped[str] = mapped_column(String(300), nullable=False)
    capital: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    cat_anual: Mapped[Decimal] = mapped_column(Numeric(8, 6), nullable=False)
    plazo_meses: Mapped[int] = mapped_column(Integer, nullable=False)
    loan_date: Mapped[date] = mapped_column(Date, nullable=False)
    cuota_mensual: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_pagado: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_intereses: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVO")

    payments: Mapped[list[LoanPaymentModel]] = relationship(
        "LoanPaymentModel",
        foreign_keys=[LoanPaymentModel.loan_id],
        lazy="selectin",
        cascade="all, delete-orphan",
    )
