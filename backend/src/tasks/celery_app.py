import asyncio
from collections.abc import Coroutine
from typing import TypeVar

from celery import Celery

from src.config import get_settings


_settings = get_settings()
celery_app = Celery(
    "file_tasks",
    broker=_settings.celery_broker_url,
    backend=_settings.celery_backend_url,
)
# Tasks are registered via ``src.tasks.__init__`` importing the pipeline module.

T = TypeVar("T")
_loop: asyncio.AbstractEventLoop | None = None


def run_async(coro: Coroutine[None, None, T]) -> T:
    """Run a coroutine on a per-process event loop reused across Celery tasks."""
    global _loop
    if _loop is None or _loop.is_closed():
        _loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_loop)
    return _loop.run_until_complete(coro)
