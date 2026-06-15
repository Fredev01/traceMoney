from fastapi import APIRouter, Depends

from src.contexts.analytics.application.queries.get_dashboard_summary.get_dashboard_summary_handler import (
    GetDashboardSummaryHandler,
)
from src.contexts.analytics.application.queries.get_dashboard_summary.get_dashboard_summary_query import (
    GetDashboardSummaryQuery,
)
from src.contexts.shared.infrastructure.dependencies import (
    get_category_repo,
    get_credit_card_repo,
    get_expense_repo,
    get_income_repo,
    get_installment_plan_repo,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard")
async def get_dashboard(
    year: int,
    month: int,
    expense_repo=Depends(get_expense_repo),
    category_repo=Depends(get_category_repo),
    income_repo=Depends(get_income_repo),
    plan_repo=Depends(get_installment_plan_repo),
    card_repo=Depends(get_credit_card_repo),
):
    handler = GetDashboardSummaryHandler(
        expense_repo=expense_repo,
        category_repo=category_repo,
        income_repo=income_repo,
        plan_repo=plan_repo,
        card_repo=card_repo,
    )
    result = await handler.handle(GetDashboardSummaryQuery(year=year, month=month))
    return vars(result)
