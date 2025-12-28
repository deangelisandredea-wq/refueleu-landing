
import pytest
from unittest.mock import MagicMock, patch
from uuid import uuid4
from datetime import date
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from app.main import app
from app.core.db import get_session
from app.models import (
    Doc, DocExtraction, ReportingPeriod, Org, User, 
    ExtractionStatus, DeliveryStatus, FuelDelivery, ExceptionTicket,
    UnionAirport, Counterparty
)
from app.agents.schemas import ReconciliationResult, ProposedDelivery, ProposedException

# Setup In-Memory DB for Testing
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, pool_recycle=3600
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

def test_reconciliation_perfect_match(session: Session, client: TestClient):
    # 1. Setup Base Data
    org = Org(name="Test Org")
    session.add(org)
    session.commit()
    
    user = User(org_id=org.id, email="test@example.com", full_name="Tester", role="admin")
    session.add(user)
    
    period = ReportingPeriod(
        org_id=org.id, name="2025-Q1", start_date=date(2025, 1, 1), end_date=date(2025, 3, 31)
    )
    session.add(period)
    
    airport = UnionAirport(code="LHR", name="Heathrow", country_code="GB")
    session.add(airport)
    
    supplier = Counterparty(org_id=org.id, name="TestFuel", type="supplier")
    session.add(supplier)
    
    session.commit()
    
    # 2. Setup Docs (Delivery Note & Invoice)
    doc_dn = Doc(
        org_id=org.id, filename="dn.pdf", uploaded_by=user.id, 
        reporting_period_id=period.id, status=ExtractionStatus.VALIDATED,
        file_path="s3://bucket/dn.pdf", file_hash="hash1"
    )
    doc_inv = Doc(
        org_id=org.id, filename="inv.pdf", uploaded_by=user.id,
        reporting_period_id=period.id, status=ExtractionStatus.VALIDATED,
        file_path="s3://bucket/inv.pdf", file_hash="hash2"
    )
    session.add(doc_dn)
    session.add(doc_inv)
    session.commit()
    
    # Add dummy extractions
    session.add(DocExtraction(doc_id=doc_dn.id, extracted_data={"type": "delivery_note", "vol": 1000}, status=ExtractionStatus.VALIDATED))
    session.add(DocExtraction(doc_id=doc_inv.id, extracted_data={"type": "invoice", "vol": 1000}, status=ExtractionStatus.VALIDATED))
    session.commit()

    # 3. Mock Agent Response (Perfect Match)
    mock_result = ReconciliationResult(
        period_id=period.id,
        proposed_deliveries=[
            ProposedDelivery(
                delivery_temp_id="temp_1",
                airport="LHR",
                supplier="TestFuel",
                delivery_date="2025-01-15",
                fuel_type="Jet A-1",
                total_volume_liters=1000.0,
                saf_volume_liters=0.0,
                synthetic_volume_liters=0.0,
                supporting_doc_ids=[str(doc_dn.id), str(doc_inv.id)],
                confidence=0.99
            )
        ],
        proposed_exceptions=[]
    )

    # Patch the AGENT Class or Method
    with patch("app.services.reconciliation.ReconcilerAgent.predict", return_value=mock_result):
        response = client.post(f"/api/v1/deliveries/reconcile?period_id={period.id}")
        
    assert response.status_code == 200
    data = response.json()
    assert data["proposed_deliveries_count"] == 1
    
    # Verify DB
    deliveries = session.exec(select(FuelDelivery)).all()
    assert len(deliveries) == 1
    d = deliveries[0]
    assert d.status == DeliveryStatus.PROPOSED
    assert d.total_volume_liters == 1000.0
    assert d.airport_id == airport.id # Logic should have resolved LHR
    assert set(d.source_doc_ids) == {str(doc_dn.id), str(doc_inv.id)}

def test_reconciliation_exception(session: Session, client: TestClient):
    # Setup essentials (Org, Period, User)
    org = Org(name="Test Org 2")
    session.add(org)
    session.commit()
    period = ReportingPeriod(org_id=org.id, name="2025-Q2", start_date=date(2025, 4, 1), end_date=date(2025, 6, 30))
    session.add(period)
    user = User(org_id=org.id, email="test2@example.com", full_name="Tester2", role="admin")
    session.add(user) # User needed for uploaded_by constraint? Yes.
    
    # Setup Conflicting Docs
    doc1 = Doc(
        org_id=org.id, filename="bad.pdf", uploaded_by=user.id, 
        reporting_period_id=period.id, status=ExtractionStatus.VALIDATED,
        file_path="s3://bucket/bad.pdf", file_hash="hash3"
    )
    session.add(doc1)
    session.add(DocExtraction(doc_id=doc1.id, extracted_data={"vol": 500}, status=ExtractionStatus.VALIDATED))
    session.commit()
    
    # Mock Exception Result
    mock_result = ReconciliationResult(
        period_id=period.id,
        proposed_deliveries=[],
        proposed_exceptions=[
            ProposedException(
                category="data_mismatch",
                title="Volume Discrepancy",
                description="Delivery Note says 500, Invoice says 600",
                evidence_doc_ids=[str(doc1.id)]
            )
        ]
    )
    
    with patch("app.services.reconciliation.ReconcilerAgent.predict", return_value=mock_result):
        response = client.post(f"/api/v1/deliveries/reconcile?period_id={period.id}")
        
    assert response.status_code == 200
    assert response.json()["exceptions_count"] == 1
    
    tickets = session.exec(select(ExceptionTicket)).all()
    assert len(tickets) == 1
    assert tickets[0].category == "data_mismatch"
