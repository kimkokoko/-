from fastapi import FastAPI

from app.api.crawl import router as crawl_router
from app.api.documents import router as documents_router
from app.api.export import router as export_router
from app.config import settings
from app.db import Base, engine


def create_app() -> FastAPI:
    app = FastAPI(title="Legal RAG MVP")
    Base.metadata.create_all(bind=engine)

    app.include_router(crawl_router, prefix=settings.api_prefix)
    app.include_router(documents_router, prefix=settings.api_prefix)
    app.include_router(export_router, prefix=settings.api_prefix)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
