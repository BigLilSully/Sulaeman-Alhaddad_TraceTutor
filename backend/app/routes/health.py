from fastapi import APIRouter

from app.schemas import HealthRead

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("", response_model=HealthRead)
def health() -> HealthRead:
    return HealthRead(status="ok", service="TraceTutor API", version="0.2.0")
