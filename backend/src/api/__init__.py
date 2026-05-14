from fastapi import APIRouter

from src.api.alerts import router as alerts_router
from src.api.files import router as files_router

api_router = APIRouter()
api_router.include_router(files_router)
api_router.include_router(alerts_router)
