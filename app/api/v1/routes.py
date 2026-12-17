from fastapi import APIRouter

from app.api.v1.schemas import Health
from app.core import db
from app.core.config import get_settings

router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=Health, tags=["system"])
def health() -> Health:
    if not get_settings().database_url:
        return Health(status="degraded", database="not_configured")
    try:
        ok = db.ping()
    except Exception:
        ok = False
    return Health(status="ok" if ok else "degraded", database="ok" if ok else "unreachable")
