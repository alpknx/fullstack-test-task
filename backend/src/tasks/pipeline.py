from celery import chain

from src.db import get_session_maker
from src.services.scan import ScanPipeline
from src.storage import get_storage
from src.tasks.celery_app import celery_app, run_async


async def _run_step(file_id: str, step_name: str) -> None:
    async with get_session_maker()() as session:
        pipeline = ScanPipeline(session, get_storage())
        await getattr(pipeline, step_name)(file_id)


@celery_app.task(name="src.tasks.scan_file_for_threats")
def scan_file_for_threats(file_id: str) -> str:
    run_async(_run_step(file_id, "scan"))
    return file_id


@celery_app.task(name="src.tasks.extract_file_metadata")
def extract_file_metadata(file_id: str) -> str:
    run_async(_run_step(file_id, "extract_metadata"))
    return file_id


@celery_app.task(name="src.tasks.send_file_alert")
def send_file_alert(file_id: str) -> str:
    run_async(_run_step(file_id, "emit_alert"))
    return file_id


def enqueue_file_pipeline(file_id: str) -> None:
    """
    Compose the scan -> metadata -> alert pipeline as a single Celery ``chain``
    instead of three independent ``.delay()`` calls daisy-chained inside each
    task. Submission stays a single broker round-trip, and the dependency
    between steps is declared in one place.
    """
    chain(
        scan_file_for_threats.si(file_id),
        extract_file_metadata.si(file_id),
        send_file_alert.si(file_id),
    ).apply_async()
