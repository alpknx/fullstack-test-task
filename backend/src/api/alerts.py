from fastapi import APIRouter

from src.api.deps import AlertServiceDep
from src.schemas import AlertItem


router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertItem])
async def list_alerts(service: AlertServiceDep) -> list[AlertItem]:
    alerts = await service.list_alerts()
    return [AlertItem.model_validate(a) for a in alerts]
