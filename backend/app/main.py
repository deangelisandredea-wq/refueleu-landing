import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.db import create_db_and_tables, DB_FILE_PATH
from app.api import docs, deliveries, compliance, export, admin
from pathlib import Path

MOCK_AI = os.environ.get("MOCK_AI", "0") == "1"

app = FastAPI(title="RefuelEU SAF Compliance OS")

# CORS Configuration for frontend
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
# Allow additional origins from env (comma-separated)
extra_origins = os.environ.get("CORS_ORIGINS", "")
if extra_origins:
    CORS_ORIGINS.extend(extra_origins.split(","))

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    if MOCK_AI:
        print("[MOCK_AI] Backend running in MOCK AI mode - no external LLM calls")

@app.get("/health")
def health():
    db_path = Path(DB_FILE_PATH)
    return {
        "status": "ok",
        "mock_ai": MOCK_AI,
        "version": "0.1.0",
        "db_path": str(db_path),
        "db_exists": db_path.exists()
    }

from app.core.api_key import get_api_key
from fastapi import Depends

app.include_router(docs.router, prefix="/api/v1/docs", tags=["docs"], dependencies=[Depends(get_api_key)])
app.include_router(deliveries.router, prefix="/api/v1/deliveries", tags=["deliveries"], dependencies=[Depends(get_api_key)])
app.include_router(compliance.router, prefix="/api/v1/compliance", tags=["compliance"], dependencies=[Depends(get_api_key)])
app.include_router(export.router, prefix="/api/v1/export", tags=["export"], dependencies=[Depends(get_api_key)])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"], dependencies=[Depends(get_api_key)])
