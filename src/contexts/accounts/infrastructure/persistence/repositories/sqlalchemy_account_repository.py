import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.domain.account.account import Account, AccountMovement
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountId, AccountType
from src.contexts.accounts.infrastructure.persistence.models.account_model import AccountModel
from src.contexts.accounts.infrastructure.persistence.models.account_movement_model import (
    AccountMovementModel,
)


class SqlAlchemyAccountRepository(AccountRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, account: Account) -> None:
        existing = await self._session.get(AccountModel, str(account.id.value))
        model = self._to_model(account)
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

        for movement in account.movements:
            existing_mv = await self._session.get(AccountMovementModel, str(movement.id))
            if not existing_mv:
                self._session.add(self._movement_to_model(movement))

    async def find_by_id(self, account_id: AccountId) -> Account | None:
        model = await self._session.get(AccountModel, str(account_id.value))
        return self._to_entity(model) if model else None

    async def find_all(self) -> list[Account]:
        result = await self._session.execute(select(AccountModel).order_by(AccountModel.bank_name))
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, account_id: AccountId) -> None:
        model = await self._session.get(AccountModel, str(account_id.value))
        if model:
            await self._session.delete(model)

    @staticmethod
    def _to_model(account: Account) -> AccountModel:
        return AccountModel(
            id=str(account.id.value),
            account_type=account.account_type.value,
            bank_name=account.bank_name,
            color=account.color,
            credit_limit=account.credit_limit,
            cut_day=account.cut_day,
            payment_due_day=account.payment_due_day,
            created_at=account.created_at,
        )

    @staticmethod
    def _movement_to_model(mv: AccountMovement) -> AccountMovementModel:
        return AccountMovementModel(
            id=str(mv.id),
            account_id=str(mv.account_id),
            movement_type=mv.movement_type,
            amount=mv.amount,
            movement_date=mv.movement_date,
            note=mv.note,
            related_account_id=str(mv.related_account_id) if mv.related_account_id else None,
            created_at=mv.created_at,
        )

    @staticmethod
    def _to_entity(model: AccountModel) -> Account:
        movements = [
            AccountMovement(
                id=uuid.UUID(mv.id),
                account_id=uuid.UUID(mv.account_id),
                movement_type=mv.movement_type,
                amount=Decimal(str(mv.amount)),
                movement_date=mv.movement_date,
                note=mv.note,
                related_account_id=(
                    uuid.UUID(mv.related_account_id) if mv.related_account_id else None
                ),
                created_at=mv.created_at,
            )
            for mv in (model.movements or [])
        ]
        return Account(
            id=AccountId(uuid.UUID(model.id)),
            account_type=AccountType(model.account_type),
            bank_name=model.bank_name,
            color=model.color,
            credit_limit=(
                Decimal(str(model.credit_limit)) if model.credit_limit is not None else None
            ),
            cut_day=model.cut_day,
            payment_due_day=model.payment_due_day,
            created_at=model.created_at,
            movements=movements,
        )
