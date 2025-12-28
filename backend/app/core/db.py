from sqlmodel import create_engine, Session
from pathlib import Path
import os

# Compute absolute path for DB file relative to this file's location
# This ensures DB is always at backend/refueleu.db regardless of cwd
_THIS_DIR = Path(__file__).parent  # backend/app/core/
_BACKEND_DIR = _THIS_DIR.parent.parent  # backend/
DB_FILE_PATH = (_BACKEND_DIR / "refueleu.db").absolute()

# Allow override via environment variable
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DB_FILE_PATH}")

# Configure engine args
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, echo=True, connect_args=connect_args)

def get_session():
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    from app import models  # Import models to register them
    from sqlmodel import SQLModel
    SQLModel.metadata.create_all(engine)
