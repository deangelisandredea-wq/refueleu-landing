import pytest
from datetime import date
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core.db import get_session
from app.models import (
    Org, User, ReportingPeriod, FuelDelivery, 
    ComplianceRun, ComplianceCheck, DeliveryStatus
)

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

def test_compliance_run_happy_path(session: Session, client: TestClient):
    # 1. Setup Data
    org = Org(name="Test Org E")
    session.add(org)
    session.commit()
    
    user = User(org_id=org.id, email="auditor@example.com", full_name="Auditor", role="auditor")
    session.add(user)
    
    period = ReportingPeriod(
        org_id=org.id, name="2025-Q3", 
        start_date=date(2025, 7, 1), end_date=date(2025, 9, 30)
    )
    session.add(period)
    session.commit()
    
    # 2. Add Deliveries (Compliant Example)
    # 1000L total, 50L SAF (5% > 2% target)
    d1 = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id,
        status=DeliveryStatus.VALIDATED,
        delivery_date=date(2025, 7, 15),
        airport_id=uuid4(), supplier_id=uuid4(),
        total_volume_liters=1000.0,
        saf_volume_liters=50.0,
        source_doc_ids=["doc_1"] # Lineage present
    )
    session.add(d1)
    session.commit()
    
    # 3. Run Compliance
    response = client.post(
        "/api/v1/compliance/runs",
        params={"period_id": str(period.id), "user_id": str(user.id)}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["result"] == "pass" # Should pass C1 (lineage) and C2 (target)
    
    # 4. Verify Checks in DB
    run_id = UUID(data["run_id"])
    checks = session.exec(select(ComplianceCheck).where(ComplianceCheck.run_id == run_id)).all()
    
    c1 = next(c for c in checks if c.check_code == "C1")
    assert c1.result == "pass"
    
    c2 = next(c for c in checks if c.check_code == "C2")
    assert c2.result == "pass" # 5% > 2%

def test_compliance_run_failures(session: Session, client: TestClient):
    # 1. Setup Data
    org = Org(name="Test Org Fail")
    session.add(org)
    session.commit()
    user = User(org_id=org.id, email="auditor2@example.com", full_name="Auditor2", role="auditor")
    session.add(user)
    period = ReportingPeriod(org_id=org.id, name="2025-Q4", start_date=date(2025, 10, 1), end_date=date(2025, 12, 31))
    session.add(period)
    session.commit()

    # 2. Add Bad Deliveries
    # Failure 1: No Lineage (C1 Fail)
    # Failure 2: Low SAF (C2 Fail) -> 1000L total, 0 SAF (0% < 2%)
    d1 = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id,
        status=DeliveryStatus.VALIDATED,
        delivery_date=date(2025, 10, 1),
        airport_id=uuid4(), supplier_id=uuid4(),
        total_volume_liters=1000.0,
        saf_volume_liters=0.0,
        source_doc_ids=[] # ERROR: No lineage
    )
    session.add(d1)
    session.commit()
    
    # 3. Run Compliance
    response = client.post(
        "/api/v1/compliance/runs",
        params={"period_id": str(period.id), "user_id": str(user.id)}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == "fail" # Overall fail
    
    # 4. Verify Checks
    run_id = UUID(data["run_id"])
    checks = session.exec(select(ComplianceCheck).where(ComplianceCheck.run_id == run_id)).all()
    
    c1 = next(c for c in checks if c.check_code == "C1")
    assert c1.result == "fail"
    assert c1.evidence_links == [str(d1.id)] # Should link to the bad delivery
    
    c2 = next(c for c in checks if c.check_code == "C2")
    assert c2.result == "fail" # 0% SAF
