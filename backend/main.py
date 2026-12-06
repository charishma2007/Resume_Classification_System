import io
import os
import re
import pickle
from pathlib import Path
from typing import Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from services.classification_service import (
    load_ml_artifacts,
    clean_text,
    CATEGORY_MAP,
    classify_text
)
from routes.classification import router as classification_router
from routes.bulk_screening import router as bulk_router
from routes.job_matching import router as job_matching_router
from routes.reports import router as reports_router

# Load ML artifacts during startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[INFO] Starting Resume Screening & Classification System...")
    try:
        load_ml_artifacts()
        print("[INFO] ML models & vectorizers initialized successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to load ML artifacts: {e}")
    yield
    print("[INFO] Shutting down Resume Screening API...")

app = FastAPI(
    title="Resume Classification & Recruiter Screening Platform",
    description=(
        "Production-grade recruitment automation platform supporting individual resume "
        "classification, bulk candidate screening, and job description-based matching with Word export."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount modular routers
app.include_router(classification_router)
app.include_router(bulk_router)
app.include_router(job_matching_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {
        "status": "healthy",
        "service": "Resume Classification & Recruiter Screening Platform",
        "version": "2.0.0",
        "modules": [
            "Single Resume Classifier",
            "Module A: Bulk Resume Screening",
            "Module B: Job Description-Based Matching",
            "Word DOCX Report Generation"
        ],
        "categories": list(CATEGORY_MAP.values()),
    }

@app.get("/health")
def health_check():
    model, tfidf = load_ml_artifacts()
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "tfidf_loaded": tfidf is not None,
        "classes_count": len(CATEGORY_MAP),
        "supported_roles": list(CATEGORY_MAP.values())
    }

# Expose model, tfidf, CATEGORY_MAP at module level for compatibility
try:
    model, tfidf = load_ml_artifacts()
except Exception:
    model, tfidf = None, None

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
