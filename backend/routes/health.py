from fastapi import APIRouter
import os
import datetime

router = APIRouter(tags=["Health"])

@router.get("/health")
def health_check():
    model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saven_model.joblib")
    model_exists = os.path.exists(model_path)

    return {
        "status": "healthy",
        "service": "SAVEN Energy Assistant Backend API",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "ml_model_status": "ready" if model_exists else "not_loaded",
        "database": "sqlite",
        "version": "1.0.0"
    }
