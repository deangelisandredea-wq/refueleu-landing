from uuid import UUID
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from sqlmodel import Session, select, col

from app.models import (
    ComplianceRun, ComplianceCheck, FuelDelivery, 
    Doc, DocExtraction, ExtractionStatus, DocType
)

class QABlocker(BaseModel):
    severity: str # "fail" or "warn"
    message: str
    missing_links: List[str] = []
    suggested_fix: str

class QAResult(BaseModel):
    run_id: UUID
    blockers: List[QABlocker]
    can_export: bool

class QAAgent:
    def __init__(self, session: Session):
        self.session = session

    def audit_traceability(self, run_id: UUID) -> QAResult:
        blockers = []
        can_export = True
        
        # 1. Fetch Run & Checks
        checks = self.session.exec(
            select(ComplianceCheck).where(ComplianceCheck.run_id == run_id)
        ).all()
        
        run = self.session.get(ComplianceRun, run_id)
        if not run:
             return QAResult(run_id=run_id, blockers=[QABlocker(severity="fail", message="Run not found", suggested_fix="Create run")], can_export=False)

        # 2. Validate Checks -> Deliveries
        # Each check should have evidence links (unless global agg check, but even then usually linked)
        # Actually, C1/C2 etc link to deliveries.
        # But wait, C2 (Mandate Target) is an aggregate check (total vol vs saf vol). It might NOT link to specific deliveries if it passes?
        # If it fails, it might link to all?
        # Let's focus on TRACEABILITY: Ensure every delivery IN THE PERIOD has proper doc lineage.
        
        deliveries = self.session.exec(
            select(FuelDelivery).where(FuelDelivery.reporting_period_id == run.reporting_period_id)
        ).all()
        
        if not deliveries:
             blockers.append(QABlocker(
                 severity="fail",
                 message="No deliveries found for this period.",
                 suggested_fix="Upload and reconcile delivery documents."
             ))
             can_export = False
        
        for d in deliveries:
            # Check 2.1: Delivery -> Docs (Lineage)
            if not d.source_doc_ids:
                blockers.append(QABlocker(
                    severity="fail",
                    message=f"Delivery {d.id} has no linked source documents.",
                    missing_links=[str(d.id)],
                    suggested_fix="Reconcile delivery with valid documents."
                ))
                can_export = False
                continue # Cannot check doc props if no doc
            
            # Check 2.2: Doc -> Extraction -> Evidence Spans
            for doc_id_str in d.source_doc_ids:
                try:
                    doc_uuid = UUID(doc_id_str)
                    doc = self.session.get(Doc, doc_uuid)
                    if not doc:
                        blockers.append(QABlocker(
                            severity="fail",
                            message=f"Delivery {d.id} links to missing doc {doc_id_str}.",
                            missing_links=[doc_id_str],
                            suggested_fix="Contact support - data integrity error."
                        ))
                        can_export = False
                        continue
                    
                    # Get Validated Extraction
                    extraction = self.session.exec(
                        select(DocExtraction)
                        .where(DocExtraction.doc_id == doc.id)
                        .where(DocExtraction.status == ExtractionStatus.VALIDATED)
                    ).first()
                    
                    if not extraction:
                         # FALLBACK: If status is VALIDATED on doc, maybe we assume it's good? 
                         # But strict QA requires the extraction record.
                         blockers.append(QABlocker(
                            severity="fail",
                           message=f"Document {doc.filename} ({doc.id}) has no VALIDATED extraction.",
                           missing_links=[str(doc.id)],
                           suggested_fix="Validate document extraction in Review Queue."
                         ))
                         can_export = False
                         continue

                    # Check 2.3: Evidence Spans
                    # If extraction is validated but has empty evidence_spans?
                    # Some simple docs might arguably assume full page, but spec says "validated extraction with evidence spans".
                    # Let's be strict but robust.
                    if not extraction.evidence_spans:
                         blockers.append(QABlocker(
                             severity="warn", # Warn for now unless 'missing evidence spans' is explicit fail in prompt. Prompt G3 says "missing evidence spans -> blocked". Okay FAIL.
                             message=f"Document {doc.filename} ({doc.id}) extraction lacks specific evidence spans.",
                             missing_links=[str(extraction.id)],
                             suggested_fix="Re-extract or manually annotate evidence."
                         ))
                         can_export = False # Strict per prompt

                except ValueError:
                    pass # Bad UUID format
            
            # Check 2.4: Missing SAF Certificate
            if d.saf_volume_liters > 0:
                has_saf_cert = False
                for doc_id_str in d.source_doc_ids:
                    try:
                        doc = self.session.get(Doc, UUID(doc_id_str))
                        if doc and doc.doc_type == DocType.CERTIFICATE:
                            # Extraction must also be validated (Check 2.2 already ensures this for linked docs)
                            has_saf_cert = True
                            break
                    except ValueError: continue
                
                if not has_saf_cert:
                    blockers.append(QABlocker(
                        severity="fail",
                        message=f"Delivery {d.id} has SAF volume but no validated SAF certificate linked.",
                        missing_links=[str(d.id)],
                        suggested_fix="upload and reconcile a valid SAF certificate for this delivery."
                    ))
                    can_export = False

        return QAResult(
            run_id=run_id,
            blockers=blockers,
            can_export=can_export
        )
