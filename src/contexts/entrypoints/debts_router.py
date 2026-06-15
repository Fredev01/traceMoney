from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.contexts.debts.application.commands.add_extra_payment.add_extra_payment_command import (
    AddExtraPaymentCommand,
)
from src.contexts.debts.application.commands.add_extra_payment.add_extra_payment_handler import (
    AddExtraPaymentHandler,
)
from src.contexts.debts.application.commands.create_credit_card.create_credit_card_command import (
    CreateCreditCardCommand,
)
from src.contexts.debts.application.commands.create_credit_card.create_credit_card_handler import (
    CreateCreditCardHandler,
)
from src.contexts.debts.application.commands.create_installment_plan.create_installment_plan_command import (
    CreateInstallmentPlanCommand,
)
from src.contexts.debts.application.commands.create_installment_plan.create_installment_plan_handler import (
    CreateInstallmentPlanHandler,
)
from src.contexts.debts.application.commands.mark_payment_as_paid.mark_payment_as_paid_command import (
    MarkPaymentAsPaidCommand,
)
from src.contexts.debts.application.commands.mark_payment_as_paid.mark_payment_as_paid_handler import (
    MarkPaymentAsPaidHandler,
)
from src.contexts.debts.application.queries.find_debts_by_month.find_debts_by_month_handler import (
    FindDebtsByMonthHandler,
)
from src.contexts.debts.application.queries.find_debts_by_month.find_debts_by_month_query import (
    FindDebtsByMonthQuery,
)
from src.contexts.shared.domain.domain_exception import DomainException
from src.contexts.shared.infrastructure.dependencies import (
    get_credit_card_repo,
    get_event_bus,
    get_installment_plan_repo,
    get_uow,
)

router = APIRouter(prefix="/debts", tags=["debts"])


class CreateCreditCardPayload(BaseModel):
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str = "#6366f1"


class CreateInstallmentPlanPayload(BaseModel):
    credit_card_id: str
    concept: str
    total_amount: Decimal
    num_installments: int
    annual_interest_rate: Decimal = Decimal("0")
    purchase_date: date


class MarkPaymentAsPaidPayload(BaseModel):
    paid_amount: Decimal | None = None


class AddExtraPaymentPayload(BaseModel):
    extra_amount: Decimal


@router.get("/cards")
async def get_cards(repo=Depends(get_credit_card_repo)):
    cards = await repo.find_all()
    return [
        {
            "id": str(c.id),
            "bank_name": c.bank_name,
            "credit_limit": c.credit_limit,
            "cut_day": c.cut_day,
            "payment_due_day": c.payment_due_day,
            "color": c.color,
        }
        for c in cards
    ]


@router.post("/cards", status_code=status.HTTP_201_CREATED)
async def create_credit_card(
    payload: CreateCreditCardPayload,
    repo=Depends(get_credit_card_repo),
    uow=Depends(get_uow),
):
    handler = CreateCreditCardHandler(repo, uow)
    card_id = await handler.handle(CreateCreditCardCommand(**payload.model_dump()))
    return {"id": card_id}


@router.post("/plans", status_code=status.HTTP_201_CREATED)
async def create_installment_plan(
    payload: CreateInstallmentPlanPayload,
    repo=Depends(get_installment_plan_repo),
    uow=Depends(get_uow),
    bus=Depends(get_event_bus),
):
    try:
        handler = CreateInstallmentPlanHandler(repo, uow, bus)
        plan_id = await handler.handle(
            CreateInstallmentPlanCommand(
                credit_card_id=payload.credit_card_id,
                concept=payload.concept,
                total_amount=payload.total_amount,
                num_installments=payload.num_installments,
                annual_interest_rate=payload.annual_interest_rate,
                purchase_date=payload.purchase_date,
            )
        )
        return {"id": plan_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.post("/plans/{plan_id}/payments/{payment_id}/pay", status_code=status.HTTP_204_NO_CONTENT)
async def mark_payment_as_paid(
    plan_id: str,
    payment_id: str,
    payload: MarkPaymentAsPaidPayload,
    repo=Depends(get_installment_plan_repo),
    uow=Depends(get_uow),
):
    try:
        handler = MarkPaymentAsPaidHandler(repo, uow)
        await handler.handle(
            MarkPaymentAsPaidCommand(plan_id=plan_id, payment_id=payment_id, paid_amount=payload.paid_amount)
        )
    except DomainException as e:
        raise HTTPException(status_code=404 if "NOT_FOUND" in e.code else 422, detail={"code": e.code, "message": e.message})


@router.post("/plans/{plan_id}/extra-payment", status_code=status.HTTP_204_NO_CONTENT)
async def add_extra_payment(
    plan_id: str,
    payload: AddExtraPaymentPayload,
    repo=Depends(get_installment_plan_repo),
    uow=Depends(get_uow),
    bus=Depends(get_event_bus),
):
    try:
        handler = AddExtraPaymentHandler(repo, uow, bus)
        await handler.handle(AddExtraPaymentCommand(plan_id=plan_id, extra_amount=payload.extra_amount))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/month")
async def get_debts_by_month(
    year: int,
    month: int,
    plan_repo=Depends(get_installment_plan_repo),
    card_repo=Depends(get_credit_card_repo),
):
    handler = FindDebtsByMonthHandler(plan_repo, card_repo)
    result = await handler.handle(FindDebtsByMonthQuery(year=year, month=month))
    return {
        "year": result.year,
        "month": result.month,
        "total": result.total,
        "payments": [vars(p) for p in result.payments],
    }
