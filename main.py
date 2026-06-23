from src.web.app_factory import create_app
from src.shared.infrastructure.settings import settings

app = create_app()

if __name__ == "__main__":
    import uvicorn

    # TLS opcional: si settings.ssl_certfile/ssl_keyfile están definidos
    # (vía .env), uvicorn sirve HTTPS. Si no, queda en HTTP plano.
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        ssl_certfile=settings.ssl_certfile,
        ssl_keyfile=settings.ssl_keyfile,
    )
