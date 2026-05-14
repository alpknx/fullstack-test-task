from pathlib import Path
from typing import BinaryIO

from fastapi import UploadFile

from src.config import get_settings


class FileStorage:
    def __init__(self, root: Path) -> None:
        self._root = root
        self._root.mkdir(parents=True, exist_ok=True)

    def path_for(self, stored_name: str) -> Path:
        return self._root / stored_name

    def exists(self, stored_name: str) -> bool:
        return self.path_for(stored_name).exists()

    def delete(self, stored_name: str) -> None:
        path = self.path_for(stored_name)
        if path.exists():
            path.unlink()

    async def stream_to_disk(self, upload: UploadFile, stored_name: str) -> int:
        """
        Stream UploadFile chunks straight to disk and return total bytes written.

        Avoids materialising the whole upload in memory the way ``upload.read()``
        + ``Path.write_bytes()`` would. Memory stays flat regardless of file size.
        """
        chunk_size = get_settings().upload_chunk_size
        total = 0
        target = self.path_for(stored_name)
        with target.open("wb") as out:
            while chunk := await upload.read(chunk_size):
                out.write(chunk)
                total += len(chunk)
        return total

    def iter_bytes(self, stored_name: str, chunk_size: int = 1024 * 1024) -> "_ByteIterator":
        return _ByteIterator(self.path_for(stored_name), chunk_size)

    def open_binary(self, stored_name: str) -> BinaryIO:
        return self.path_for(stored_name).open("rb")


class _ByteIterator:
    def __init__(self, path: Path, chunk_size: int) -> None:
        self._path = path
        self._chunk_size = chunk_size

    def __iter__(self):
        with self._path.open("rb") as fh:
            while chunk := fh.read(self._chunk_size):
                yield chunk


def get_storage() -> FileStorage:
    return FileStorage(get_settings().storage_dir)
