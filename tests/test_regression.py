
import pytest
import sys
from datetime import date
from uuid import uuid4
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.pool import StaticPool
from app.models import (
    Org, User, ReportingPeriod, FuelDelivery, 
    ComplianceRun, ComplianceCheck, DeliveryStatus,
    Doc, ExtractionStatus, CheckSeverity, DocExtraction
)
from app.agents.qa_agent import QAAgent
from app.services.rules_engine import RulesEngine
from app.services.compliance import ComplianceService

# Mock WeasyPrint for dependencies if needed (though regression mainly tests logic)
from unittest.mock import MagicMock
sys.modules["weasyprint"] = MagicMock()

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

def setup_baseline(session):
    org = Org(name="Reg Org")
    session.add(org); session.commit()
    user = User(org_id=org.id, email="reg@test.com", full_name="Reg")
    session.add(user); session.commit()
    period = ReportingPeriod(org_id=org.id, name="2025-Q1", start_date=date(2025,1,1), end_date=date(2025,3,31))
    session.add(period); session.commit()
    return org, user, period

def test_regression_perfect_lineage(session):
    # Scenario 1: Perfect Lineage (Pass)
    org, user, period = setup_baseline(session)
    doc = Doc(org_id=org.id, filename="d.pdf", file_path="k", file_hash="h", uploaded_by=user.id)
    session.add(doc); session.commit()
    session.add(DocExtraction(doc_id=doc.id, status=ExtractionStatus.VALIDATED, extracted_data={}, evidence_spans=[{"p":1}]))
    session.commit()
    
    d = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, status=DeliveryStatus.VALIDATED,
        delivery_date=date(2025,1,15), airport_id=uuid4(), supplier_id=uuid4(),
        total_volume_liters=1000, saf_volume_liters=50, # 5%
        source_doc_ids=[str(doc.id)]
    )
    session.add(d); session.commit()
    
    # Run Compliance
    srv = ComplianceService(session)
    run = srv.run_compliance(period.id, user.id)
    assert run.status == "pass"
    
    # Run QA
    qa = QAAgent(session)
    res = qa.audit_traceability(run.id)
    assert res.can_export is True
    assert len(res.blockers) == 0

def test_regression_missing_evidence_spans(session):
    # Scenario 3: Missing Evidence Spans (QA Fail)
    org, user, period = setup_baseline(session)
    doc = Doc(org_id=org.id, filename="d.pdf", file_path="k", file_hash="h", uploaded_by=user.id)
    session.add(doc); session.commit()
    # validated but empty evidence
    session.add(DocExtraction(doc_id=doc.id, status=ExtractionStatus.VALIDATED, extracted_data={}, evidence_spans=[]))
    session.commit()
    
    d = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, status=DeliveryStatus.VALIDATED,
        delivery_date=date(2025,1,15), airport_id=uuid4(), supplier_id=uuid4(),
        source_doc_ids=[str(doc.id)]
    )
    session.add(d); session.commit()
    
    run = ComplianceService(session).run_compliance(period.id, user.id)
    res = QAAgent(session).audit_traceability(run.id)
    
    assert res.can_export is False
    assert any("evidence spans" in b.message for b in res.blockers)

def test_regression_saf_share_missing(session):
    # Scenario 9: SAF Share Missing (Rule Fail)
    # 1000L total, 0 SAF -> 0% < 2% target -> C2 Fail
    org, user, period = setup_baseline(session)
    doc = Doc(org_id=org.id, filename="d.pdf", file_path="k", file_hash="h", uploaded_by=user.id)
    session.add(doc); session.commit()
    session.add(DocExtraction(doc_id=doc.id, status=ExtractionStatus.VALIDATED, extracted_data={}, evidence_spans=[{"p":1}]))
    session.commit()
    
    d = FuelDelivery(
        org_id=org.id, reporting_period_id=period.id, status=DeliveryStatus.VALIDATED,
        delivery_date=date(2025,1,15), airport_id=uuid4(), supplier_id=uuid4(),
        total_volume_liters=1000, saf_volume_liters=0, # 0%
        source_doc_ids=[str(doc.id)]
    )
    session.add(d); session.commit()
    
    run = ComplianceService(session).run_compliance(period.id, user.id)
    
    # Check compliance result
    assert run.status == "fail" # due to C2 check failure? 
    # Wait, implementation of C2 says "severity=WARN" for target miss.
    # C1 (Lineage) is FAIL. 
    # Check C2 specific
    c2 = next(c for c in run.checks if c.check_code == "C2")
    assert c2.result == "fail"
    assert c2.severity == CheckSeverity.WARN # Target miss is WARN in RulesEngine.py
    
    # QA should still pass export if traceability is fine
    res = QAAgent(session).audit_traceability(run.id)
    assert res.can_export is True 
    # The requirement said "SAF Share Missing -> fail", likely referring to compliance check fail, not export block.
    # User prompt G user req says "if can_export=true -> proceed".
    # And G3 says "synthetic share missing when required -> fail" in regression.
    # So this test matches expectation: Compliance Check Fails, but Export might be allowed if Policy permits WARN.
    # Prompt user review said: "Warn: Only non-blocking...".
    # So valid test.

def test_regression_no_deliveries(session):
    # Scenario 8: Empty Period
    org, user, period = setup_baseline(session)
    run = ComplianceService(session).run_compliance(period.id, user.id)
    res = QAAgent(session).audit_traceability(run.id)
    
    assert res.can_export is False
    assert any("No deliveries found" in b.message for b in res.blockers)
