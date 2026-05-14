from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.enums import AlertLevel, ProcessingStatus, ScanStatus
from src.models import Alert, StoredFile
from src.repositories import AlertRepository, FileRepository
from src.storage import FileStorage


SUSPICIOUS_EXTENSIONS = {".exe", ".bat", ".cmd", ".sh", ".js"}
PDF_MIME_TYPES = {"application/pdf", "application/octet-stream"}
PAGE_MARKER = b"/Type /Page"


class ScanPipeline:
    """
    Encapsulates the post-upload pipeline: threat scan -> metadata extraction
    -> alert creation. Each step is callable independently so Celery tasks can
    drive them, but they share the same code path used by services.
    """

    def __init__(self, session: AsyncSession, storage: FileStorage) -> None:
        self._session = session
        self._storage = storage
        self._files = FileRepository(session)
        self._alerts = AlertRepository(session)

    async def scan(self, file_id: str) -> bool:
        file_item = await self._files.get(file_id)
        if not file_item:
            return False

        file_item.processing_status = ProcessingStatus.PROCESSING
        reasons = self._collect_threat_reasons(file_item)
        file_item.scan_status = ScanStatus.SUSPICIOUS if reasons else ScanStatus.CLEAN
        file_item.scan_details = ", ".join(reasons) if reasons else "no threats found"
        file_item.requires_attention = bool(reasons)
        await self._session.commit()
        return True

    @staticmethod
    def _collect_threat_reasons(file_item: StoredFile) -> list[str]:
        reasons: list[str] = []
        extension = Path(file_item.original_name).suffix.lower()

        if extension in SUSPICIOUS_EXTENSIONS:
            reasons.append(f"suspicious extension {extension}")

        if file_item.size > get_settings().suspicious_size_threshold:
            reasons.append("file is larger than 10 MB")

        if extension == ".pdf" and file_item.mime_type not in PDF_MIME_TYPES:
            reasons.append("pdf extension does not match mime type")

        return reasons

    async def extract_metadata(self, file_id: str) -> None:
        file_item = await self._files.get(file_id)
        if not file_item:
            return

        if not self._storage.exists(file_item.stored_name):
            file_item.processing_status = ProcessingStatus.FAILED
            file_item.scan_status = file_item.scan_status or ScanStatus.FAILED
            file_item.scan_details = "stored file not found during metadata extraction"
            await self._session.commit()
            return

        metadata: dict = {
            "extension": Path(file_item.original_name).suffix.lower(),
            "size_bytes": file_item.size,
            "mime_type": file_item.mime_type,
        }

        if file_item.mime_type.startswith("text/"):
            metadata.update(self._text_metadata(file_item.stored_name))
        elif file_item.mime_type == "application/pdf":
            metadata["approx_page_count"] = self._pdf_page_count(file_item.stored_name)

        file_item.metadata_json = metadata
        file_item.processing_status = ProcessingStatus.PROCESSED
        await self._session.commit()

    def _text_metadata(self, stored_name: str) -> dict[str, int]:
        lines = 0
        chars = 0
        for chunk in self._storage.iter_bytes(stored_name):
            text = chunk.decode("utf-8", errors="ignore")
            lines += text.count("\n")
            chars += len(text)
        return {"line_count": max(lines, 1) if chars else 0, "char_count": chars}

    def _pdf_page_count(self, stored_name: str) -> int:
        count = 0
        overlap = b""
        for chunk in self._storage.iter_bytes(stored_name):
            buf = overlap + chunk
            count += buf.count(PAGE_MARKER)
            overlap = buf[-(len(PAGE_MARKER) - 1):] if len(PAGE_MARKER) > 1 else b""
        return max(count, 1)

    async def emit_alert(self, file_id: str) -> None:
        file_item = await self._files.get(file_id)
        if not file_item:
            return

        if file_item.processing_status == ProcessingStatus.FAILED:
            alert = Alert(file_id=file_id, level=AlertLevel.CRITICAL, message="File processing failed")
        elif file_item.requires_attention:
            alert = Alert(
                file_id=file_id,
                level=AlertLevel.WARNING,
                message=f"File requires attention: {file_item.scan_details}",
            )
        else:
            alert = Alert(file_id=file_id, level=AlertLevel.INFO, message="File processed successfully")

        await self._alerts.add(alert)
        await self._session.commit()
