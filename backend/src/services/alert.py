from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert
from src.repositories import AlertRepository


class AlertService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._alerts = AlertRepository(session)

    async def list_alerts(self) -> list[Alert]:
        return await self._alerts.list_()
