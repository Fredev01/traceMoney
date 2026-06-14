from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from dateutil.relativedelta import relativedelta


@dataclass(frozen=True)
class InstallmentResult:
    month_number: int
    due_date: date
    amount: Decimal


class InstallmentCalculator:
    @staticmethod
    def calculate(
        total_amount: Decimal,
        num_installments: int,
        annual_interest_rate: Decimal,
        start_date: date,
        cut_day: int,
        payment_due_day: int,
    ) -> list[InstallmentResult]:
        if annual_interest_rate == Decimal("0"):
            return InstallmentCalculator._calculate_msi(
                total_amount, num_installments, start_date, cut_day, payment_due_day
            )
        return InstallmentCalculator._calculate_with_interest(
            total_amount, num_installments, annual_interest_rate, start_date, cut_day, payment_due_day
        )

    @staticmethod
    def _first_due_date(purchase_date: date, cut_day: int, payment_due_day: int) -> date:
        # Find the cut date of the billing cycle that contains the purchase
        if purchase_date.day <= cut_day:
            cut_date = purchase_date.replace(day=cut_day)
        else:
            cut_date = (purchase_date + relativedelta(months=1)).replace(day=cut_day)

        # Payment due in same month as cut if payment_due_day > cut_day, otherwise next month
        if payment_due_day > cut_day:
            due_year, due_month = cut_date.year, cut_date.month
        else:
            next_month = cut_date + relativedelta(months=1)
            due_year, due_month = next_month.year, next_month.month

        return InstallmentCalculator._due_date_for_month(due_year, due_month, payment_due_day)

    @staticmethod
    def _due_date_for_month(year: int, month: int, payment_due_day: int) -> date:
        last_day = monthrange(year, month)[1]
        return date(year, month, min(payment_due_day, last_day))

    @staticmethod
    def _calculate_msi(
        total: Decimal, n: int, start_date: date, cut_day: int, payment_due_day: int
    ) -> list[InstallmentResult]:
        base = (total / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        first_due = InstallmentCalculator._first_due_date(start_date, cut_day, payment_due_day)
        results = []
        accumulated = Decimal("0")
        for i in range(n):
            amount = base if i < n - 1 else total - accumulated
            if i == 0:
                due_date = first_due
            else:
                target = first_due + relativedelta(months=i)
                due_date = InstallmentCalculator._due_date_for_month(target.year, target.month, payment_due_day)
            results.append(InstallmentResult(month_number=i + 1, due_date=due_date, amount=amount))
            accumulated += base
        return results

    @staticmethod
    def _calculate_with_interest(
        total: Decimal, n: int, annual_rate: Decimal, start_date: date, cut_day: int, payment_due_day: int
    ) -> list[InstallmentResult]:
        monthly_rate = annual_rate / Decimal("12") / Decimal("100")
        factor = (1 + monthly_rate) ** n
        monthly_payment = (total * monthly_rate * factor / (factor - 1)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        first_due = InstallmentCalculator._first_due_date(start_date, cut_day, payment_due_day)
        results = []
        for i in range(n):
            if i == 0:
                due_date = first_due
            else:
                target = first_due + relativedelta(months=i)
                due_date = InstallmentCalculator._due_date_for_month(target.year, target.month, payment_due_day)
            results.append(InstallmentResult(month_number=i + 1, due_date=due_date, amount=monthly_payment))
        return results

    @staticmethod
    def recalculate_after_extra_payment(
        pending_amounts: list[Decimal],
        pending_dates: list[date],
        extra_amount: Decimal,
        annual_interest_rate: Decimal,
    ) -> list[InstallmentResult]:
        remaining_balance = sum(pending_amounts) - extra_amount
        if remaining_balance <= Decimal("0"):
            return []

        n = len(pending_amounts)
        if annual_interest_rate == Decimal("0"):
            base = (remaining_balance / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            results = []
            accumulated = Decimal("0")
            for i, due_date in enumerate(pending_dates):
                amount = base if i < n - 1 else remaining_balance - accumulated
                results.append(InstallmentResult(month_number=i + 1, due_date=due_date, amount=amount))
                accumulated += base
            return results

        monthly_rate = annual_interest_rate / Decimal("12") / Decimal("100")
        factor = (1 + monthly_rate) ** n
        monthly_payment = (remaining_balance * monthly_rate * factor / (factor - 1)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        return [
            InstallmentResult(month_number=i + 1, due_date=due_date, amount=monthly_payment)
            for i, due_date in enumerate(pending_dates)
        ]
