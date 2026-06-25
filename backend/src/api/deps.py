from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_session_maker
from src.services import AlertService, FileService
from src.storage import FileStorage, get_storage


async def session_dependency() -> AsyncIterator[AsyncSession]:
    async with get_session_maker()() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(session_dependency)]
StorageDep = Annotated[FileStorage, Depends(get_storage)]


def get_file_service(session: SessionDep, storage: StorageDep) -> FileService:
    return FileService(session, storage)


def get_alert_service(session: SessionDep) -> AlertService:
    return AlertService(session)


FileServiceDep = Annotated[FileService, Depends(get_file_service)]
AlertServiceDep = Annotated[AlertService, Depends(get_alert_service)]
