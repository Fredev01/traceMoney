from fastapi import APIRouter, Depends

from src.contexts.accounts.application.queries.get_account_status_query import GetAccountStatusQuery
from src.contexts.analytics.application.queries.get_dashboard_summary_query import (
    GetDashboardSummaryQuery,
)
from src.shared.application.query_bus import QueryBus
from src.web.dependencies import get_query_bus

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard")
async def get_dashboard(
    year: int,
    month: int,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(GetDashboardSummaryQuery(year=year, month=month))
    return vars(result)


@router.get("/cards/{account_id}/status")
async def get_card_status(
    account_id: str,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(GetAccountStatusQuery(account_id=account_id))
    if result is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail={"code": "ACCOUNT_NOT_FOUND", "message": "Cuenta no encontrada."},
        )
    return vars(result)
