from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.exceptions import (
    DomainError,
    EmptyUploadError,
    FileNotFoundError,
    StoredFileMissingError,
)


_STATUS_BY_EXC: dict[type[DomainError], tuple[int, str]] = {
    FileNotFoundError: (status.HTTP_404_NOT_FOUND, "File not found"),
    StoredFileMissingError: (status.HTTP_404_NOT_FOUND, "Stored file not found"),
    EmptyUploadError: (status.HTTP_400_BAD_REQUEST, "File is empty"),
}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def _handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        code, default_message = _STATUS_BY_EXC.get(
            type(exc), (status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal error")
        )
        return JSONResponse(status_code=code, content={"detail": str(exc) or default_message})
