
import pytest
import sys
from unittest.mock import MagicMock
from datetime import date
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core.db import get_session
from app.models import (
    Org, User, ReportingPeriod, FuelDelivery, 
    ComplianceRun, ComplianceCheck, DeliveryStatus,
    Doc, ExtractionStatus, AuditLog, DocExtraction, CheckSeverity
)
from app.agents.qa_agent import QAAgent

# Mock WeasyPrint
mock_wp = MagicMock()
sys.modules["weasyprint"] = mock_wp
def side_effect_write_pdf(target):
    with open(target, "w") as f:
        f.write("mock")
mock_wp.HTML.return_value.write_pdf.side_effect = side_effect_write_pdf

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

def test_qa_agent_traceability_fail(session: Session):
    # 1. Setup Run that should fail QA
    org = Org(name="QA Org")
    period = ReportingPeriod(org_id=org.id, name="P1", start_date=date(2025,1,1), end_date=date(2025,1,31))
    user = User(org_id=org.id, email="qa@test.com", full_name="QA")
    session.add(org)
    session.add(period)
    session.add(user)
    session.commit()
    
    # 2. Add Delivery with NO Docs
    d1 = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, 
        status=DeliveryStatus.VALIDATED, delivery_date=date(2025,1,10),
        airport_id=uuid4(), supplier_id=uuid4(),
        source_doc_ids=[] # FAIL
    )
    session.add(d1)
    
    run = ComplianceRun(reporting_period_id=period.id, run_by=user.id, status="pass", total_volume=100, saf_volume=0, synthetic_volume=0, saf_share=0, synthetic_share=0)
    session.add(run)
    session.add(ComplianceCheck(run_id=run.id, check_code="C1", severity=CheckSeverity.INFO, result="pass", message="ok"))
    session.commit()
    
    # 3. Test Agent Directly
    agent = QAAgent(session)
    result = agent.audit_traceability(run.id)
    
    assert result.can_export is False
    assert len(result.blockers) > 0
    assert result.blockers[0].severity == "fail"
    assert "no linked source documents" in result.blockers[0].message

def test_export_gate_blocked(session: Session, client: TestClient):
    # Reuse setup logic or create new
    # Quick setup: blocked run
    org = Org(name="Gate Org")
    period = ReportingPeriod(org_id=org.id, name="P2", start_date=date(2025,1,1), end_date=date(2025,1,31))
    user = User(org_id=org.id, email="gate@test.com", full_name="Gate")
    session.add(org); session.add(period); session.add(user); session.commit()
    
    d1 = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, 
        status=DeliveryStatus.VALIDATED, delivery_date=date(2025,1,10),
        airport_id=uuid4(), supplier_id=uuid4(),
        source_doc_ids=[] # FAIL
    )
    session.add(d1)
    run = ComplianceRun(reporting_period_id=period.id, run_by=user.id, status="pass", total_volume=100, saf_volume=0, synthetic_volume=0, saf_share=0, synthetic_share=0)
    session.add(run); session.commit()
    
    response = client.post("/api/v1/export/audit-pack", params={"run_id": str(run.id), "user_id": str(user.id)})
    
    assert response.status_code == 409
    assert "Export Blocked" in response.text

def test_export_gate_success(session: Session, client: TestClient):
    # Setup VALID run
    org = Org(name="Success Org")
    period = ReportingPeriod(org_id=org.id, name="P3", start_date=date(2025,1,1), end_date=date(2025,1,31))
    user = User(org_id=org.id, email="success@test.com", full_name="Success")
    session.add(org); session.add(period); session.add(user); session.commit()
    
    doc = Doc(org_id=org.id, filename="doc.pdf", file_path="key", file_hash="h", uploaded_by=user.id)
    session.add(doc); session.commit()
    
    # Valid extractions with evidence
    ext = DocExtraction(doc_id=doc.id, status=ExtractionStatus.VALIDATED, extracted_data={}, evidence_spans=[{"page": 1}])
    session.add(ext); session.commit()
    
    d1 = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, 
        status=DeliveryStatus.VALIDATED, delivery_date=date(2025,1,10),
        airport_id=uuid4(), supplier_id=uuid4(),
        source_doc_ids=[str(doc.id)] # Valid Link
    )
    session.add(d1)
    
    run = ComplianceRun(reporting_period_id=period.id, run_by=user.id, status="pass", total_volume=100, saf_volume=0, synthetic_volume=0, saf_share=0, synthetic_share=0)
    session.add(run); session.commit()
    
    response = client.post("/api/v1/export/audit-pack", params={"run_id": str(run.id), "user_id": str(user.id)})
    
    assert response.status_code == 200
    data = response.json()
    assert "download_url" in data
    
    # Check Audit Log
    logs = session.query(AuditLog).all()
    assert len(logs) == 1
    assert logs[0].action == "export_created"
