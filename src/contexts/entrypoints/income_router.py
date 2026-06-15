from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.contexts.income.application.commands.create_income.create_income_command import (
    CreateIncomeCommand,
)
from src.contexts.income.application.commands.create_income.create_income_handler import (
    CreateIncomeHandler,
)
from src.contexts.income.application.commands.delete_income.delete_income_command import (
    DeleteIncomeCommand,
)
from src.contexts.income.application.commands.delete_income.delete_income_handler import (
    DeleteIncomeHandler,
)
from src.contexts.income.application.queries.find_income_by_month.find_income_by_month_handler import (
    FindIncomeByMonthHandler,
)
from src.contexts.income.application.queries.find_income_by_month.find_income_by_month_query import (
    FindIncomeByMonthQuery,
)
from src.contexts.shared.domain.domain_exception import DomainException
from src.contexts.shared.infrastructure.dependencies import get_income_repo, get_uow

router = APIRouter(prefix="/income", tags=["income"])


class CreateIncomePayload(BaseModel):
    amount: Decimal
    source: str
    income_date: date
    note: str | None = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_income(
    payload: CreateIncomePayload,
    repo=Depends(get_income_repo),
    uow=Depends(get_uow),
):
    try:
        handler = CreateIncomeHandler(repo, uow)
        income_id = await handler.handle(
            CreateIncomeCommand(
                amount=payload.amount,
                source=payload.source,
                income_date=payload.income_date,
                note=payload.note,
            )
        )
        return {"id": income_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_income(
    income_id: str,
    repo=Depends(get_income_repo),
    uow=Depends(get_uow),
):
    try:
        handler = DeleteIncomeHandler(repo, uow)
        await handler.handle(DeleteIncomeCommand(income_id=income_id))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/month")
async def get_income_by_month(year: int, month: int, repo=Depends(get_income_repo)):
    handler = FindIncomeByMonthHandler(repo)
    result = await handler.handle(FindIncomeByMonthQuery(year=year, month=month))
    return [vars(r) for r in result]
