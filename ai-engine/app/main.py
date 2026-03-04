from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routers import predictions, health
from app.services.model_loader import ModelLoader


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models on startup"""
    print("🚀 Loading ML models...")
    ModelLoader.load_all_models()
    print("✅ Models loaded successfully!")
    yield
    print("👋 Shutting down AI Engine...")


import os

app = FastAPI(
    title="SmartTrackAI - AI Engine",
    description="ML prediction service with SHAP explainability",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
origins = [
    "http://localhost:3000", 
    "http://localhost:3001"
]
env_origins = os.environ.get("ALLOWED_ORIGINS")
if env_origins:
    origins.extend(env_origins.split(","))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(predictions.router, prefix="/predict", tags=["Predictions"])
