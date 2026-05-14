import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from src.enums import ProcessingStatus
from src.exceptions import EmptyUploadError, FileNotFoundError, StoredFileMissingError
from src.models import StoredFile
from src.repositories import FileRepository
from src.storage import FileStorage


class FileService:
    def __init__(self, session: AsyncSession, storage: FileStorage) -> None:
        self._session = session
        self._storage = storage
        self._files = FileRepository(session)

    async def list_files(self) -> list[StoredFile]:
        return await self._files.list_()

    async def get_file(self, file_id: str) -> StoredFile:
        file_item = await self._files.get(file_id)
        if not file_item:
            raise FileNotFoundError(file_id)
        return file_item

    async def get_download(self, file_id: str) -> tuple[StoredFile, Path]:
        file_item = await self.get_file(file_id)
        if not self._storage.exists(file_item.stored_name):
            raise StoredFileMissingError(file_item.stored_name)
        return file_item, self._storage.path_for(file_item.stored_name)

    async def create_file(self, title: str, upload: UploadFile) -> StoredFile:
        file_id = str(uuid4())
        suffix = Path(upload.filename or "").suffix
        stored_name = f"{file_id}{suffix}"

        size = await self._storage.stream_to_disk(upload, stored_name)
        if size == 0:
            self._storage.delete(stored_name)
            raise EmptyUploadError()

        file_item = StoredFile(
            id=file_id,
            title=title,
            original_name=upload.filename or stored_name,
            stored_name=stored_name,
            mime_type=(
                upload.content_type
                or mimetypes.guess_type(stored_name)[0]
                or "application/octet-stream"
            ),
            size=size,
            processing_status=ProcessingStatus.UPLOADED,
        )
        await self._files.add(file_item)
        await self._session.commit()
        await self._session.refresh(file_item)
        return file_item

    async def update_title(self, file_id: str, title: str) -> StoredFile:
        file_item = await self.get_file(file_id)
        file_item.title = title
        await self._session.commit()
        await self._session.refresh(file_item)
        return file_item

    async def delete_file(self, file_id: str) -> None:
        file_item = await self.get_file(file_id)
        self._storage.delete(file_item.stored_name)
        await self._files.delete(file_item)
        await self._session.commit()
