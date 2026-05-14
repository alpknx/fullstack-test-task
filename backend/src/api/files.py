from fastapi import APIRouter, File, Form, UploadFile, status
from fastapi.responses import FileResponse

from src.api.deps import FileServiceDep
from src.schemas import FileItem, FileUpdate
from src.tasks.pipeline import enqueue_file_pipeline


router = APIRouter(prefix="/files", tags=["files"])


@router.get("", response_model=list[FileItem])
async def list_files(service: FileServiceDep) -> list[FileItem]:
    files = await service.list_files()
    return [FileItem.model_validate(f) for f in files]


@router.post("", response_model=FileItem, status_code=status.HTTP_201_CREATED)
async def create_file(
    service: FileServiceDep,
    title: str = Form(...),
    file: UploadFile = File(...),
) -> FileItem:
    file_item = await service.create_file(title=title, upload=file)
    enqueue_file_pipeline(file_item.id)
    return FileItem.model_validate(file_item)


@router.get("/{file_id}", response_model=FileItem)
async def get_file(file_id: str, service: FileServiceDep) -> FileItem:
    file_item = await service.get_file(file_id)
    return FileItem.model_validate(file_item)


@router.patch("/{file_id}", response_model=FileItem)
async def update_file(
    file_id: str,
    payload: FileUpdate,
    service: FileServiceDep,
) -> FileItem:
    file_item = await service.update_title(file_id=file_id, title=payload.title)
    return FileItem.model_validate(file_item)


@router.get("/{file_id}/download")
async def download_file(file_id: str, service: FileServiceDep) -> FileResponse:
    file_item, path = await service.get_download(file_id)
    return FileResponse(path=path, media_type=file_item.mime_type, filename=file_item.original_name)


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(file_id: str, service: FileServiceDep) -> None:
    await service.delete_file(file_id)
