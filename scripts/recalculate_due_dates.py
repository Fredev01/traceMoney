"""Recalculate due_date for all monthly_payments using the credit card's cut_day and payment_due_day.

Run: python scripts/recalculate_due_dates.py
"""
import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.shared.infrastructure.settings import settings
from src.contexts.debts.domain.installment_plan.installment_calculator import InstallmentCalculator
from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
    InstallmentPlanModel,
)
from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel


async def recalculate(session: AsyncSession) -> None:
    plans_result = await session.execute(select(InstallmentPlanModel))
    plans = plans_result.scalars().all()

    cards_result = await session.execute(select(CreditCardModel))
    cards = {c.id: c for c in cards_result.scalars().all()}

    updated_count = 0
    skipped_plans: list[str] = []

    for plan in plans:
        card = cards.get(plan.credit_card_id)
        if card is None:
            skipped_plans.append(plan.id)
            continue

        results = InstallmentCalculator.calculate(
            total_amount=plan.total_amount,
            num_installments=plan.num_installments,
            annual_interest_rate=plan.interest_rate,
            start_date=plan.purchase_date,
            cut_day=card.cut_day,
            payment_due_day=card.payment_due_day,
        )
        new_dates = {r.month_number: r.due_date for r in results}

        for payment in plan.payments:
            new_due = new_dates.get(payment.month_number)
            if new_due is not None and payment.due_date != new_due:
                payment.due_date = new_due
                updated_count += 1

    await session.commit()
    print(f"Listo. {updated_count} mensualidades actualizadas.")
    if skipped_plans:
        print(f"Omitidos {len(skipped_plans)} planes sin tarjeta: {skipped_plans}")


async def main() -> None:
    engine = create_async_engine(settings.database_url)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        await recalculate(session)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
