from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.contexts.expenses.application.commands.create_category_command import CreateCategoryCommand
from src.contexts.expenses.application.commands.create_expense_command import CreateExpenseCommand
from src.contexts.expenses.application.commands.delete_expense_command import DeleteExpenseCommand
from src.contexts.expenses.application.commands.update_category_command import UpdateCategoryCommand
from src.contexts.expenses.application.commands.update_expense_command import UpdateExpenseCommand
from src.contexts.expenses.application.queries.find_categories_query import FindCategoriesQuery
from src.contexts.expenses.application.queries.find_expenses_by_month_query import (
    FindExpensesByMonthQuery,
)
from src.contexts.expenses.application.queries.find_expenses_by_week_query import (
    FindExpensesByWeekQuery,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.domain.domain_exception import DomainException
from src.web.dependencies import get_command_bus, get_query_bus
from src.web.schemas.expenses import (
    CreateCategoryPayload,
    CreateExpensePayload,
    UpdateCategoryPayload,
    UpdateExpensePayload,
)

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_expense(
    payload: CreateExpensePayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        expense_id = await bus.dispatch(
            CreateExpenseCommand(
                amount=payload.amount,
                description=payload.description,
                category_id=payload.category_id,
                tag=payload.tag,
                payment_method=payload.payment_method,
                expense_date=payload.expense_date,
                account_id=payload.account_id,
            )
        )
        return {"id": expense_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.put("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_expense(
    expense_id: str,
    payload: UpdateExpensePayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(UpdateExpenseCommand(expense_id=expense_id, **payload.model_dump(exclude_none=False)))
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: str,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(DeleteExpenseCommand(expense_id=expense_id))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/week")
async def get_expenses_by_week(
    week_start: date,
    week_end: date,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(FindExpensesByWeekQuery(week_start=week_start, week_end=week_end))
    return [vars(r) for r in result]


@router.get("/month")
async def get_expenses_by_month(
    year: int,
    month: int,
    category_id: UUID | None = None,
    tag: str | None = None,
    payment_method: str | None = None,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(
        FindExpensesByMonthQuery(year=year, month=month, category_id=category_id, tag=tag, payment_method=payment_method)
    )
    return [vars(r) for r in result]


@router.get("/categories")
async def get_categories(bus: QueryBus = Depends(get_query_bus)):
    result = await bus.ask(FindCategoriesQuery())
    return [vars(r) for r in result]


@router.post("/categories", status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CreateCategoryPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        cat_id = await bus.dispatch(
            CreateCategoryCommand(name=payload.name, color=payload.color, parent_id=payload.parent_id)
        )
        return {"id": cat_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.put("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_category(
    category_id: str,
    payload: UpdateCategoryPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            UpdateCategoryCommand(category_id=category_id, name=payload.name, color=payload.color)
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )
