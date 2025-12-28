from typing import List, Optional
from datetime import date
from sqlmodel import Session
from app.models import FuelDelivery, ComplianceCheck, ComplianceRun, CheckSeverity

class RulesEngine:
    MANDATE_TARGETS = {
        2025: 0.02, # 2%
        2030: 0.06, # 6%
    }
    
    def run_checks(self, run_id: str, deliveries: List[FuelDelivery]) -> List[ComplianceCheck]:
        checks = []
        
        # C1: Lineage Check (Blocker)
        # Strategy: Check EVERY delivery. If ANY fail, the check fails.
        c1_failures = []
        for d in deliveries:
            if not d.source_doc_ids or len(d.source_doc_ids) == 0:
                c1_failures.append(str(d.id))
        
        if c1_failures:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C1",
                severity=CheckSeverity.FAIL,
                result="fail",
                message=f"Found {len(c1_failures)} deliveries with missing document lineage.",
                evidence_links=c1_failures
            ))
        else:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C1",
                severity=CheckSeverity.FAIL, # Severity means "if fail, then..."
                result="pass",
                message="All deliveries have traceable document lineage."
            ))

        # C2: Mandate Target (Warn/Info for now, or Fail if strict)
        # Calculate Share
        total_vol = sum(d.total_volume_liters for d in deliveries)
        saf_vol = sum(d.saf_volume_liters for d in deliveries)
        
        saf_share = (saf_vol / total_vol) if total_vol > 0 else 0.0
        
        # Determine target year (mock logic: assume 2025 for now or infer from delivery dates)
        target_year = 2025
        target_share = self.MANDATE_TARGETS.get(target_year, 0.02)
        
        if saf_share >= target_share:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C2",
                severity=CheckSeverity.WARN,
                result="pass",
                message=f"SAF Share {saf_share:.2%} meets target {target_share:.2%}."
            ))
        else:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C2",
                severity=CheckSeverity.WARN,
                result="fail",
                message=f"SAF Share {saf_share:.2%} is below target {target_share:.2%}."
            ))
            
        # C3: Data Integrity (Vol > 0)
        c3_failures = [str(d.id) for d in deliveries if d.total_volume_liters <= 0]
        if c3_failures:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C3",
                severity=CheckSeverity.FAIL,
                result="fail",
                message=f"Found {len(c3_failures)} deliveries with invalid volume.",
                evidence_links=c3_failures
            ))
        else:
            checks.append(ComplianceCheck(
                run_id=run_id,
                check_code="C3",
                severity=CheckSeverity.FAIL,
                result="pass",
                message="All deliveries have valid volumes."
            ))
            
        return checks
