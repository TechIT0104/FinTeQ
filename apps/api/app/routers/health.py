from fastapi import APIRouter
from ..services.ml.model_service import model_service

router = APIRouter()

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.get("/health/model")
def model_health():
    return {"ready": bool(model_service.ready())}
