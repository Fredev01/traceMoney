from sqlalchemy.ext.asyncio import AsyncSession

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
from src.contexts.debts.application.handlers.add_extra_payment_handler import AddExtraPaymentHandler
from src.contexts.debts.application.handlers.cancel_installment_plan_handler import (
    CancelInstallmentPlanHandler,
)
from src.contexts.debts.application.handlers.cancel_personal_loan_handler import (
    CancelPersonalLoanHandler,
)
from src.contexts.debts.application.handlers.create_credit_card_handler import (
    CreateCreditCardHandler,
)
from src.contexts.debts.application.handlers.create_installment_plan_handler import (
    CreateInstallmentPlanHandler,
)
from src.contexts.debts.application.handlers.create_personal_loan_handler import (
    CreatePersonalLoanHandler,
)
from src.contexts.debts.application.handlers.find_all_active_plans_handler import (
    FindAllActivePlansHandler,
)
from src.contexts.debts.application.handlers.find_credit_cards_handler import FindCreditCardsHandler
from src.contexts.debts.application.handlers.find_debts_by_month_handler import (
    FindDebtsByMonthHandler,
)
from src.contexts.debts.application.handlers.find_loan_by_id_handler import FindLoanByIdHandler
from src.contexts.debts.application.handlers.find_personal_loans_by_month_handler import (
    FindPersonalLoansByMonthHandler,
)
from src.contexts.debts.application.handlers.mark_loan_payment_as_paid_handler import (
    MarkLoanPaymentAsPaidHandler,
)
from src.contexts.debts.application.handlers.mark_payment_as_paid_handler import (
    MarkPaymentAsPaidHandler,
)
from src.contexts.debts.application.handlers.mark_payments_as_paid_handler import (
    MarkPaymentsAsPaidHandler,
)
from src.contexts.debts.application.handlers.update_credit_card_handler import (
    UpdateCreditCardHandler,
)
from src.contexts.debts.application.handlers.update_installment_plan_handler import (
    UpdateInstallmentPlanHandler,
)
from src.contexts.debts.application.handlers.update_personal_loan_handler import (
    UpdatePersonalLoanHandler,
)
from src.contexts.debts.application.queries.find_all_active_plans_query import (
    FindAllActivePlansQuery,
)
from src.contexts.debts.application.queries.find_credit_cards_query import FindCreditCardsQuery
from src.contexts.debts.application.queries.find_debts_by_month_query import FindDebtsByMonthQuery
from src.contexts.debts.application.queries.find_loan_by_id_query import FindLoanByIdQuery
from src.contexts.debts.application.queries.find_personal_loans_by_month_query import (
    FindPersonalLoansByMonthQuery,
)
from src.contexts.debts.infrastructure.persistence.query_models.credit_card_read_repository import (
    CreditCardReadRepository,
)
from src.contexts.debts.infrastructure.persistence.query_models.debt_read_repository import (
    DebtReadRepository,
)
from src.contexts.debts.infrastructure.persistence.query_models.personal_loan_read_repository import (
    PersonalLoanReadRepository,
)
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_credit_card_repository import (
    SqlAlchemyCreditCardRepository,
)
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_installment_plan_repository import (
    SqlAlchemyInstallmentPlanRepository,
)
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_personal_loan_repository import (
    SqlAlchemyPersonalLoanRepository,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.messaging.outbox_writer import OutboxWriter


def register_commands(bus: CommandBus, session: AsyncSession, outbox: OutboxWriter) -> None:
    card_repo = SqlAlchemyCreditCardRepository(session)
    plan_repo = SqlAlchemyInstallmentPlanRepository(session)
    loan_repo = SqlAlchemyPersonalLoanRepository(session)
    bus.register(CreateCreditCardCommand, CreateCreditCardHandler(card_repo))
    bus.register(UpdateCreditCardCommand, UpdateCreditCardHandler(card_repo))
    bus.register(CreateInstallmentPlanCommand, CreateInstallmentPlanHandler(plan_repo, outbox, card_repo))
    bus.register(MarkPaymentAsPaidCommand, MarkPaymentAsPaidHandler(plan_repo))
    bus.register(AddExtraPaymentCommand, AddExtraPaymentHandler(plan_repo, outbox))
    bus.register(CreatePersonalLoanCommand, CreatePersonalLoanHandler(loan_repo))
    bus.register(MarkLoanPaymentAsPaidCommand, MarkLoanPaymentAsPaidHandler(loan_repo))
    bus.register(MarkPaymentsAsPaidCommand, MarkPaymentsAsPaidHandler(plan_repo))
    bus.register(CancelInstallmentPlanCommand, CancelInstallmentPlanHandler(plan_repo))
    bus.register(UpdateInstallmentPlanCommand, UpdateInstallmentPlanHandler(plan_repo, card_repo))
    bus.register(CancelPersonalLoanCommand, CancelPersonalLoanHandler(loan_repo))
    bus.register(UpdatePersonalLoanCommand, UpdatePersonalLoanHandler(loan_repo))


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    debt_read = DebtReadRepository(session)
    card_read = CreditCardReadRepository(session)
    loan_read = PersonalLoanReadRepository(session)
    bus.register(FindDebtsByMonthQuery, FindDebtsByMonthHandler(debt_read))
    bus.register(FindCreditCardsQuery, FindCreditCardsHandler(card_read))
    bus.register(FindPersonalLoansByMonthQuery, FindPersonalLoansByMonthHandler(loan_read))
    bus.register(FindAllActivePlansQuery, FindAllActivePlansHandler(debt_read))
    bus.register(FindLoanByIdQuery, FindLoanByIdHandler(loan_read))
