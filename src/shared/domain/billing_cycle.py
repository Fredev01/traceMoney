from calendar import monthrange
from datetime import date

from dateutil.relativedelta import relativedelta


def due_date_for_month(year: int, month: int, payment_due_day: int) -> date:
    last_day = monthrange(year, month)[1]
    return date(year, month, min(payment_due_day, last_day))


def first_due_date(purchase_date: date, cut_day: int, payment_due_day: int) -> date:
    if purchase_date.day <= cut_day:
        cut_date = purchase_date.replace(day=cut_day)
    else:
        cut_date = (purchase_date + relativedelta(months=1)).replace(day=cut_day)

    if payment_due_day > cut_day:
        due_year, due_month = cut_date.year, cut_date.month
    else:
        next_month = cut_date + relativedelta(months=1)
        due_year, due_month = next_month.year, next_month.month

    return due_date_for_month(due_year, due_month, payment_due_day)


def current_cycle_window(today: date, cut_day: int) -> tuple[date, date]:
    """Return (cycle_start, cut_date) for the current open billing cycle.

    The open cycle starts the day after the last cut and ends on cut_day of
    the current (or next) month.
    """
    if today.day <= cut_day:
        cut_date = today.replace(day=cut_day)
        prev_month = today - relativedelta(months=1)
        try:
            cycle_start = prev_month.replace(day=cut_day + 1)
        except ValueError:
            cycle_start = (prev_month + relativedelta(months=1)).replace(day=1)
    else:
        cut_date = (today + relativedelta(months=1)).replace(day=cut_day)
        cycle_start = today.replace(day=cut_day + 1)

    return cycle_start, cut_date
