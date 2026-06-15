from fastapi import APIRouter, Depends, HTTPException, status

from src.contexts.debts.application.commands.add_extra_payment_command import AddExtraPaymentCommand
from src.contexts.debts.application.commands.cancel_installment_plan_command import (
    CancelInstallmentPlanCommand,
)
from src.contexts.debts.application.commands.cancel_personal_loan_command import (
    CancelPersonalLoanCommand,
)
from src.contexts.debts.application.commands.create_credit_card_command import (
    CreateCreditCardCommand,
)
from src.contexts.debts.application.commands.create_installment_plan_command import (
    CreateInstallmentPlanCommand,
)
from src.contexts.debts.application.commands.create_personal_loan_command import (
    CreatePersonalLoanCommand,
)
from src.contexts.debts.application.commands.mark_loan_payment_as_paid_command import (
    MarkLoanPaymentAsPaidCommand,
)
from src.contexts.debts.application.commands.mark_payment_as_paid_command import (
    MarkPaymentAsPaidCommand,
)
from src.contexts.debts.application.commands.mark_payments_as_paid_command import (
    MarkPaymentsAsPaidCommand,
)
from src.contexts.debts.application.commands.update_credit_card_command import (
    UpdateCreditCardCommand,
)
from src.contexts.debts.application.commands.update_installment_plan_command import (
    UpdateInstallmentPlanCommand,
)
from src.contexts.debts.application.commands.update_personal_loan_command import (
    UpdatePersonalLoanCommand,
)
from src.contexts.debts.application.queries.find_all_active_plans_query import (
    FindAllActivePlansQuery,
)
from src.contexts.debts.application.queries.find_debts_by_month_query import FindDebtsByMonthQuery
from src.contexts.debts.application.queries.find_loan_by_id_query import FindLoanByIdQuery
from src.contexts.debts.application.queries.find_personal_loans_by_month_query import (
    FindPersonalLoansByMonthQuery,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.domain.domain_exception import DomainException
from src.web.dependencies import get_command_bus, get_query_bus
from src.web.schemas.debts import (
    AddExtraPaymentPayload,
    BulkMarkPaymentsAsPaidPayload,
    CreateCreditCardPayload,
    CreateInstallmentPlanPayload,
    CreatePersonalLoanPayload,
    MarkLoanPaymentAsPaidPayload,
    MarkPaymentAsPaidPayload,
    UpdateCreditCardPayload,
    UpdateInstallmentPlanPayload,
    UpdatePersonalLoanPayload,
)

router = APIRouter(prefix="/debts", tags=["debts"])


@router.get("/cards")
async def get_cards(bus: QueryBus = Depends(get_query_bus)):
    from src.contexts.debts.application.queries.find_credit_cards_query import FindCreditCardsQuery
    cards = await bus.ask(FindCreditCardsQuery())
    return [vars(c) for c in cards]


@router.post("/cards", status_code=status.HTTP_201_CREATED)
async def create_credit_card(
    payload: CreateCreditCardPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    card_id = await bus.dispatch(CreateCreditCardCommand(**payload.model_dump()))
    return {"id": card_id}


@router.put("/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_credit_card(
    card_id: str,
    payload: UpdateCreditCardPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(UpdateCreditCardCommand(card_id=card_id, **payload.model_dump()))
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.get("/plans/active")
async def get_active_plans(bus: QueryBus = Depends(get_query_bus)):
    plans = await bus.ask(FindAllActivePlansQuery())
    return [vars(p) | {"payments": [vars(pay) for pay in p.payments]} for p in plans]


@router.post("/plans", status_code=status.HTTP_201_CREATED)
async def create_installment_plan(
    payload: CreateInstallmentPlanPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        plan_id = await bus.dispatch(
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
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            MarkPaymentAsPaidCommand(plan_id=plan_id, payment_id=payment_id, paid_amount=payload.paid_amount)
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if "NOT_FOUND" in e.code else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.post("/plans/{plan_id}/payments/bulk-pay", status_code=status.HTTP_204_NO_CONTENT)
async def bulk_mark_payments_as_paid(
    plan_id: str,
    payload: BulkMarkPaymentsAsPaidPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            MarkPaymentsAsPaidCommand(
                plan_id=plan_id,
                payment_ids=tuple(payload.payment_ids),
                paid_amount=payload.paid_amount,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.post("/plans/{plan_id}/extra-payment", status_code=status.HTTP_204_NO_CONTENT)
async def add_extra_payment(
    plan_id: str,
    payload: AddExtraPaymentPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(AddExtraPaymentCommand(plan_id=plan_id, extra_amount=payload.extra_amount))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/month")
async def get_debts_by_month(
    year: int,
    month: int,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(FindDebtsByMonthQuery(year=year, month=month))
    return {
        "year": result.year,
        "month": result.month,
        "total": result.total,
        "payments": [vars(p) for p in result.payments],
    }


@router.delete("/plans/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_installment_plan(
    plan_id: str,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(CancelInstallmentPlanCommand(plan_id=plan_id))
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.put("/plans/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_installment_plan(
    plan_id: str,
    payload: UpdateInstallmentPlanPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            UpdateInstallmentPlanCommand(
                plan_id=plan_id,
                concept=payload.concept,
                total_amount=payload.total_amount,
                num_installments=payload.num_installments,
                annual_interest_rate=payload.annual_interest_rate,
                purchase_date=payload.purchase_date,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.post("/loans", status_code=status.HTTP_201_CREATED)
async def create_personal_loan(
    payload: CreatePersonalLoanPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        loan_id = await bus.dispatch(CreatePersonalLoanCommand(**payload.model_dump()))
        return {"id": loan_id}
    except Exception as e:
        from src.shared.domain.domain_exception import DomainException
        if isinstance(e, DomainException):
            raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})
        raise


@router.get("/loans/month")
async def get_loans_by_month(
    year: int,
    month: int,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(FindPersonalLoansByMonthQuery(year=year, month=month))
    return {
        "year": result.year,
        "month": result.month,
        "total": result.total,
        "payments": [vars(p) for p in result.payments],
    }


@router.get("/loans/{loan_id}")
async def get_loan_by_id(
    loan_id: str,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(FindLoanByIdQuery(loan_id=loan_id))
    if result is None:
        raise HTTPException(status_code=404, detail={"code": "LOAN_NOT_FOUND", "message": f"Préstamo '{loan_id}' no encontrado."})
    return vars(result)


@router.delete("/loans/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_personal_loan(
    loan_id: str,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(CancelPersonalLoanCommand(loan_id=loan_id))
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.put("/loans/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_personal_loan(
    loan_id: str,
    payload: UpdatePersonalLoanPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            UpdatePersonalLoanCommand(
                loan_id=loan_id,
                concept=payload.concept,
                capital=payload.capital,
                cat_anual=payload.cat_anual,
                plazo_meses=payload.plazo_meses,
                loan_date=payload.loan_date,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.post("/loans/{loan_id}/payments/{payment_id}/pay", status_code=status.HTTP_204_NO_CONTENT)
async def mark_loan_payment_as_paid(
    loan_id: str,
    payment_id: str,
    payload: MarkLoanPaymentAsPaidPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    from src.shared.domain.domain_exception import DomainException
    try:
        await bus.dispatch(
            MarkLoanPaymentAsPaidCommand(
                loan_id=loan_id,
                payment_id=payment_id,
                paid_amount=payload.paid_amount,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )
