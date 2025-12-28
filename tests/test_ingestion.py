
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core.db import get_session

# Setup In-Memory DB for Testing
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", 
        connect_args={"check_same_thread": False}, 
        poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session
    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()

def test_ingestion(session: Session, client: TestClient):
    # 1. Create dummy IDs
    period_id = uuid4()
    airport_id = uuid4()
    supplier_id = uuid4()
    
    # 2. Upload File
    file_content = b"Content of Invoice 001"
    response = client.post(
        "/api/v1/docs/upload",
        params={
            "period_id": str(period_id),
            "airport_id": str(airport_id),
            "supplier_id": str(supplier_id)
        },
        files={"file": ("invoice_001.pdf", file_content, "application/pdf")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "invoice_001.pdf"
    assert "id" in data
    doc_id = data["id"]
    
    # 3. Test Deduplication
    response_dup = client.post(
        "/api/v1/docs/upload",
        params={
            "period_id": str(period_id),
            "airport_id": str(airport_id),
            "supplier_id": str(supplier_id)
        },
        files={"file": ("invoice_001_dup.pdf", file_content, "application/pdf")} # Same content!
    )
    
    assert response_dup.status_code == 409
    
    # 4. Test Persistence
    response_get = client.get(f"/api/v1/docs/{doc_id}")
    assert response_get.status_code == 200
    assert response_get.json()["id"] == doc_id

