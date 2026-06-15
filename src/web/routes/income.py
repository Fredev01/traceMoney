from fastapi import APIRouter, Depends, HTTPException, status

from src.contexts.income.application.commands.create_income_command import CreateIncomeCommand
from src.contexts.income.application.commands.delete_income_command import DeleteIncomeCommand
from src.contexts.income.application.commands.update_income_command import UpdateIncomeCommand
from src.contexts.income.application.queries.find_income_by_month_query import (
    FindIncomeByMonthQuery,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.domain.domain_exception import DomainException
from src.web.dependencies import get_command_bus, get_query_bus
from src.web.schemas.income import CreateIncomePayload, UpdateIncomePayload

router = APIRouter(prefix="/income", tags=["income"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_income(
    payload: CreateIncomePayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        income_id = await bus.dispatch(
            CreateIncomeCommand(
                amount=payload.amount,
                source=payload.source,
                income_date=payload.income_date,
                note=payload.note,
                account_id=payload.account_id,
            )
        )
        return {"id": income_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.put("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_income(
    income_id: str,
    payload: UpdateIncomePayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            UpdateIncomeCommand(
                income_id=income_id,
                amount=payload.amount,
                source=payload.source,
                income_date=payload.income_date,
                note=payload.note,
                account_id=payload.account_id,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_income(
    income_id: str,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(DeleteIncomeCommand(income_id=income_id))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/month")
async def get_income_by_month(
    year: int,
    month: int,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(FindIncomeByMonthQuery(year=year, month=month))
    return [vars(r) for r in result]
