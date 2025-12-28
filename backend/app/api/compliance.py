from fastapi import APIRouter, Depends, HTTPException
from typing import List
from uuid import UUID, uuid4
from datetime import date
from sqlmodel import Session
from app.core.db import get_session
from app.services.compliance import ComplianceService
from app.models import ComplianceRun, ReportingPeriod, Org
from app import schemas
from pydantic import BaseModel

router = APIRouter()

class PeriodCreate(BaseModel):
    name: str
    start_date: date
    end_date: date
    org_id: UUID | None = None

@router.post("/periods")
def create_period(period: PeriodCreate, session: Session = Depends(get_session)):
    """Create a reporting period (for demo/setup purposes)."""
    try:
        # Get or create org
        if period.org_id:
            org = session.get(Org, period.org_id)
            if not org:
                # If ID provided but missing, create it anyway for demo robustness
                org = Org(id=period.org_id, name="SkyNet Airlines")
                session.add(org)
                session.commit()
                session.refresh(org)
            org_id = org.id
        else:
            # Check if any Org exists
            from sqlmodel import select
            existing_org = session.exec(select(Org)).first()
            if existing_org:
                org_id = existing_org.id
            else:
                # Create a demo org if none exists
                org = Org(id=UUID("e172fe9b-eb5d-4140-b489-766896f3cb9a"), name="SkyNet Airlines")
                session.add(org)
                session.commit()
                session.refresh(org)
                org_id = org.id
        
        rp = ReportingPeriod(
            name=period.name,
            start_date=period.start_date,
            end_date=period.end_date,
            org_id=org_id
        )
        session.add(rp)
        session.commit()
        session.refresh(rp)
        print(f"Created reporting period: {rp.name} (ID: {rp.id}) for org: {org_id}")
        return {"id": str(rp.id), "name": rp.name, "org_id": str(org_id)}
    except Exception as e:
        import traceback
        print(f"ERROR creating period: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Period creation failed: {str(e)}")

@router.get("/periods", response_model=List[schemas.ReportingPeriodOut])
def list_periods(session: Session = Depends(get_session)):
    from sqlmodel import select
    return session.exec(select(ReportingPeriod)).all()

@router.get("/runs", response_model=List[schemas.ComplianceRunOut])
def list_runs(session: Session = Depends(get_session)):
    from sqlmodel import select
    runs = session.exec(select(ComplianceRun)).all()
    # Manual mapping to ComplianceRunOut
    out = []
    for run in runs:
        out.append({
            "id": run.id,
            "periodStr": session.get(ReportingPeriod, run.reporting_period_id).name,
            "jurisdiction": "UK",
            "runDate": run.run_at,
            "status": "completed" if run.status == "pass" else "failed",
            "saf_share": run.saf_share,
            "checks": [
                {
                    "id": c.check_code,
                    "name": c.message,
                    "status": "pass" if c.result == "pass" else "fail",
                    "evidenceLinks": []
                } for c in run.checks
            ]
        })
    return out

@router.post("/runs", response_model=schemas.ComplianceRunOut)
def run_compliance(period_id: UUID, user_id: UUID, session: Session = Depends(get_session)):
    service = ComplianceService(session)
    try:
        run = service.run_compliance(period_id, user_id)
        # Return fully mapped object
        return {
            "id": run.id,
            "periodStr": session.get(ReportingPeriod, run.reporting_period_id).name,
            "jurisdiction": "UK",
            "runDate": run.run_at,
            "status": "completed" if run.status == "pass" else "failed",
            "saf_share": run.saf_share,
            "run_id": run.id,
            "result": run.status,
            "checks": [
                {
                    "id": c.check_code,
                    "name": c.message,
                    "status": "pass" if c.result == "pass" else "fail",
                    "evidenceLinks": []
                } for c in run.checks
            ]
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

