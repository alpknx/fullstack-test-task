from fastapi import APIRouter

from src.api.deps import SessionDep
from src.repositories import AlertRepository
from src.schemas import AlertItem


router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertItem])
async def list_alerts(session: SessionDep) -> list[AlertItem]:
    alerts = await AlertRepository(session).list_()
    return [AlertItem.model_validate(a) for a in alerts]
