import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database.db import engine, Base
import backend.database.models # Ensure models are loaded
from backend.routes import health, assessment, voice
from backend.services.ml_service import get_model

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SAVEN — Rural Energy Assistant Backend API",
    description="Backend service powered by Machine Learning for rural energy audit calculations, solar feasibility, and voice processing.",
    version="1.0.0"
)

# Enable CORS for local frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers under /api
app.include_router(health.router, prefix="/api")
app.include_router(assessment.router, prefix="/api")
app.include_router(voice.router, prefix="/api")

@app.on_event("startup")
def startup_event():
    print("SAVEN Backend Server starting up...")
    # Trigger model load / training check on startup
    get_model()

@app.get("/")
def root():
    return {
        "app": "SAVEN — Rural Energy Assistant API",
        "status": "online",
        "docs_url": "/docs",
        "health_check": "/api/health"
    }

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("backend.main:app", host=host, port=port, reload=True)
