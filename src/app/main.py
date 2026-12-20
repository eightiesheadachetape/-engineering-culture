"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

from fastapi import FastAPI, HTTPException

from app import __version__
from app.config import settings
from app.logging_setup import (
    RequestObservabilityMiddleware,
    configure_logging,
    logger,
    metrics_store,
)
from app.models import Item, ItemCreate
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name, version=__version__)
app.add_middleware(RequestObservabilityMiddleware)

logger.info(
    "",
    extra={"event": "service.start", "path": "/"},
)
app.include_router(summary_router)
app.include_router(reports_router)

@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def metrics() -> dict[str, object]:
    return metrics_store.snapshot()


@app.get("/items", response_model=list[Item])
def list_items() -> list[Item]:
    return storage.list_all()


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    logger.info("", extra={"event": "item.created", "path": "/items"})
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item
