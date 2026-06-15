import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from src.contexts.accounts.domain.account.value_objects import AccountId, AccountType
from src.shared.domain.aggregate_root import AggregateRoot


@dataclass
class AccountMovement:
    id: uuid.UUID
    account_id: uuid.UUID
    movement_type: str  # CAPITAL_INICIAL | AJUSTE_CAPITAL | TRANSFER_IN | TRANSFER_OUT
    amount: Decimal
    movement_date: date
    note: str | None
    related_account_id: uuid.UUID | None
    created_at: datetime

    @classmethod
    def create(
        cls,
        account_id: uuid.UUID,
        movement_type: str,
        amount: Decimal,
        movement_date: date,
        note: str | None = None,
        related_account_id: uuid.UUID | None = None,
    ) -> "AccountMovement":
        return cls(
            id=uuid.uuid4(),
            account_id=account_id,
            movement_type=movement_type,
            amount=amount,
            movement_date=movement_date,
            note=note,
            related_account_id=related_account_id,
            created_at=datetime.utcnow(),
        )


@dataclass
class Account(AggregateRoot):
    id: AccountId
    account_type: AccountType
    bank_name: str
    color: str
    credit_limit: Decimal | None
    cut_day: int | None
    payment_due_day: int | None
    created_at: datetime
    movements: list[AccountMovement] = field(default_factory=list)

    @classmethod
    def create_debit(
        cls,
        bank_name: str,
        color: str = "#6366f1",
    ) -> "Account":
        return cls(
            id=AccountId.generate(),
            account_type=AccountType.DEBITO,
            bank_name=bank_name,
            color=color,
            credit_limit=None,
            cut_day=None,
            payment_due_day=None,
            created_at=datetime.utcnow(),
            movements=[],
        )

    @classmethod
    def create_credit(
        cls,
        bank_name: str,
        credit_limit: Decimal,
        cut_day: int,
        payment_due_day: int,
        color: str = "#6366f1",
    ) -> "Account":
        return cls(
            id=AccountId.generate(),
            account_type=AccountType.CREDITO,
            bank_name=bank_name,
            color=color,
            credit_limit=credit_limit,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
            created_at=datetime.utcnow(),
            movements=[],
        )

    @classmethod
    def reconstitute_credit(
        cls,
        id: AccountId,
        bank_name: str,
        credit_limit: Decimal,
        cut_day: int,
        payment_due_day: int,
        color: str,
        created_at: datetime,
    ) -> "Account":
        return cls(
            id=id,
            account_type=AccountType.CREDITO,
            bank_name=bank_name,
            color=color,
            credit_limit=credit_limit,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
            created_at=created_at,
            movements=[],
        )

    @property
    def is_debit(self) -> bool:
        return self.account_type == AccountType.DEBITO

    @property
    def is_credit(self) -> bool:
        return self.account_type == AccountType.CREDITO

    def update(
        self,
        bank_name: str,
        color: str,
        credit_limit: Decimal | None = None,
        cut_day: int | None = None,
        payment_due_day: int | None = None,
    ) -> None:
        self.bank_name = bank_name
        self.color = color
        if self.is_credit:
            self.credit_limit = credit_limit
            self.cut_day = cut_day
            self.payment_due_day = payment_due_day

    def add_movement(
        self,
        movement_type: str,
        amount: Decimal,
        movement_date: date,
        note: str | None = None,
        related_account_id: uuid.UUID | None = None,
    ) -> AccountMovement:
        movement = AccountMovement.create(
            account_id=self.id.value,
            movement_type=movement_type,
            amount=amount,
            movement_date=movement_date,
            note=note,
            related_account_id=related_account_id,
        )
        self.movements.append(movement)
        return movement
