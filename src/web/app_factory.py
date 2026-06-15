from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.shared.infrastructure.settings import settings
from src.web.routes.accounts import router as accounts_router
from src.web.routes.analytics import router as analytics_router
from src.web.routes.debts import router as debts_router
from src.web.routes.expenses import router as expenses_router
from src.web.routes.income import router as income_router


def create_app() -> FastAPI:
    app = FastAPI(title="TraceMoney API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(expenses_router, prefix="/api/v1")
    app.include_router(income_router, prefix="/api/v1")
    app.include_router(debts_router, prefix="/api/v1")
    app.include_router(analytics_router, prefix="/api/v1")
    app.include_router(accounts_router, prefix="/api/v1")

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "service": "tracemoney"}

    return app
