from datetime import datetime, timezone
from uuid import UUID
from typing import List
from sqlmodel import Session, select
from app.models import ReportingPeriod, FuelDelivery, ComplianceRun, ComplianceCheck
from app.services.rules_engine import RulesEngine

class ComplianceService:
    def __init__(self, session: Session):
        self.session = session
        self.rules_engine = RulesEngine()

    def run_compliance(self, period_id: UUID, user_id: UUID) -> ComplianceRun:
        # 1. Fetch Period
        period = self.session.get(ReportingPeriod, period_id)
        if not period:
            raise ValueError("Reporting Period not found")
        
        # 2. Fetch Deliveries
        deliveries = self.session.exec(
            select(FuelDelivery).where(FuelDelivery.reporting_period_id == period_id)
        ).all()
        
        # 3. Calculate Stats
        total_vol = sum(d.total_volume_liters for d in deliveries)
        saf_vol = sum(d.saf_volume_liters for d in deliveries)
        syn_vol = sum(d.synthetic_volume_liters for d in deliveries)
        saf_share = (saf_vol / total_vol) if total_vol > 0 else 0.0
        syn_share = (syn_vol / total_vol) if total_vol > 0 else 0.0
        
        # 4. Run Checks
        checks = self.rules_engine.run_checks(run_id=None, deliveries=deliveries)
        
        # Determine overall status
        failed_checks = [c for c in checks if c.result == "fail"]
        status = "fail" if failed_checks else "pass"
        # Can add "at-risk" logic for warnings later
        
        # 5. Create Run Record
        run = ComplianceRun(
            reporting_period_id=period_id,
            run_by=user_id,
            run_at=datetime.now(timezone.utc),
            status=status,
            total_volume=total_vol,
            saf_volume=saf_vol,
            synthetic_volume=syn_vol,
            saf_share=saf_share,
            synthetic_share=syn_share
        )
        self.session.add(run)
        self.session.commit()
        self.session.refresh(run)
        
        # 6. Save Checks
        for check in checks:
            check.run_id = run.id
            self.session.add(check)
        
        self.session.commit()
        return run

    def get_latest_run(self, period_id: UUID) -> ComplianceRun:
        return self.session.exec(
            select(ComplianceRun)
            .where(ComplianceRun.reporting_period_id == period_id)
            .order_by(ComplianceRun.run_at.desc())
        ).first()
