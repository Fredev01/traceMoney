from fastapi import APIRouter, Depends

from src.shared.application.query_bus import QueryBus
from src.web.dependencies import get_query_bus
from src.contexts.analytics.application.queries.get_dashboard_summary_query import GetDashboardSummaryQuery

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard")
async def get_dashboard(
    year: int,
    month: int,
    bus: QueryBus = Depends(get_query_bus),
):
    result = await bus.ask(GetDashboardSummaryQuery(year=year, month=month))
    return vars(result)
