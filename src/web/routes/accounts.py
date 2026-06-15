from fastapi import APIRouter, Depends, HTTPException, status

from src.contexts.accounts.application.commands.assign_capital_command import AssignCapitalCommand
from src.contexts.accounts.application.commands.create_account_command import CreateAccountCommand
from src.contexts.accounts.application.commands.delete_account_command import DeleteAccountCommand
from src.contexts.accounts.application.commands.transfer_between_accounts_command import (
    TransferBetweenAccountsCommand,
)
from src.contexts.accounts.application.commands.update_account_command import UpdateAccountCommand
from src.contexts.accounts.application.queries.find_accounts_query import FindAccountsQuery
from src.contexts.accounts.application.queries.get_account_status_query import GetAccountStatusQuery
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.domain.domain_exception import DomainException
from src.web.dependencies import get_command_bus, get_query_bus
from src.web.schemas.accounts import (
    AssignCapitalPayload,
    CreateAccountPayload,
    TransferPayload,
    UpdateAccountPayload,
)

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("")
async def list_accounts(bus: QueryBus = Depends(get_query_bus)):
    result = await bus.ask(FindAccountsQuery())
    return [vars(a) for a in result]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_account(
    payload: CreateAccountPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        account_id = await bus.dispatch(
            CreateAccountCommand(
                account_type=payload.account_type,
                bank_name=payload.bank_name,
                color=payload.color,
                credit_limit=payload.credit_limit,
                cut_day=payload.cut_day,
                payment_due_day=payload.payment_due_day,
            )
        )
        return {"id": account_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.put("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_account(
    account_id: str,
    payload: UpdateAccountPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            UpdateAccountCommand(
                account_id=account_id,
                bank_name=payload.bank_name,
                color=payload.color,
                credit_limit=payload.credit_limit,
                cut_day=payload.cut_day,
                payment_due_day=payload.payment_due_day,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: str,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(DeleteAccountCommand(account_id=account_id))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.post("/{account_id}/capital", status_code=status.HTTP_204_NO_CONTENT)
async def assign_capital(
    account_id: str,
    payload: AssignCapitalPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            AssignCapitalCommand(
                account_id=account_id,
                amount=payload.amount,
                movement_date=payload.movement_date,
                note=payload.note,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.post("/{account_id}/transfer", status_code=status.HTTP_204_NO_CONTENT)
async def transfer(
    account_id: str,
    payload: TransferPayload,
    bus: CommandBus = Depends(get_command_bus),
):
    try:
        await bus.dispatch(
            TransferBetweenAccountsCommand(
                source_account_id=account_id,
                target_account_id=payload.target_account_id,
                amount=payload.amount,
                transfer_date=payload.transfer_date,
                note=payload.note,
            )
        )
    except DomainException as e:
        raise HTTPException(
            status_code=404 if e.code.endswith("NOT_FOUND") else 422,
            detail={"code": e.code, "message": e.message},
        )


@router.get("/{account_id}/status")
async def get_account_status(
    account_id: str,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(GetAccountStatusQuery(account_id=account_id))
    if result is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "ACCOUNT_NOT_FOUND", "message": "Cuenta no encontrada."},
        )
    return vars(result)


@router.get("/{account_id}/movements")
async def get_movements(
    account_id: str,
    bus: QueryBus = Depends(get_query_bus),
):
    from src.contexts.accounts.application.queries.get_account_movements_query import (
        GetAccountMovementsQuery,
    )
    result = await bus.ask(GetAccountMovementsQuery(account_id=account_id))
    return [vars(m) for m in result]
