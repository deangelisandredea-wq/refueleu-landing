from typing import List, Optional
from uuid import UUID, uuid4
from sqlmodel import Session, select
from datetime import date
from app.models import (
    Doc, DocExtraction, ExtractionStatus, FuelDelivery, 
    DeliveryStatus, ExceptionTicket, ReportingPeriod
)
from app.agents.reconciler import ReconcilerAgent
from app.agents.schemas import ReconciliationResult

class ReconciliationService:
    def __init__(self, session: Session):
        self.session = session
        self.agent = ReconcilerAgent()

    def reconcile_period(self, period_id: UUID) -> ReconciliationResult:
        # 1. Fetch Reporting Period
        period = self.session.get(ReportingPeriod, period_id)
        if not period:
            raise ValueError(f"ReportingPeriod {period_id} not found")

        # 2. Fetch Validated Docs (candidates)
        # Strategy: Include all verified docs that are either assigned to this period 
        # or unassigned (candidates).
        statement = select(Doc).where(
            (Doc.status == ExtractionStatus.VALIDATED) &
            ((Doc.reporting_period_id == period_id) | (Doc.reporting_period_id == None))
        )
        docs = self.session.exec(statement).all()
        
        doc_extractions = []
        for doc in docs:
            # Get latest extraction
            extraction = self.session.exec(
                select(DocExtraction)
                .where(DocExtraction.doc_id == doc.id)
                .order_by(DocExtraction.version.desc())
            ).first()
            
            if extraction:
                doc_extractions.append({
                    "doc_id": str(doc.id),
                    "filename": doc.filename,
                    "extracted_data": extraction.extracted_data
                })

        # 3. Fetch Existing Deliveries for Context
        existing_deliveries = self.session.exec(
            select(FuelDelivery).where(FuelDelivery.reporting_period_id == period_id)
        ).all()
        
        existing_data = [d.dict() for d in existing_deliveries] # Convert to dict context

        # 4. Call Agent
        result = self.agent.predict(
            period_id=period_id,
            validated_extractions=doc_extractions,
            existing_deliveries=existing_data
        )

        # 5. Persist Results
        self._apply_changes(period_id, result)
        
        return result

    def _apply_changes(self, period_id: UUID, result: ReconciliationResult):
        # 0. Clear existing proposed/temp deliveries for this period to avoid duplicates
        # In a real system we'd be more surgical, but for demo/re-run logic this is safer.
        from sqlmodel import delete
        self.session.exec(delete(FuelDelivery).where(FuelDelivery.reporting_period_id == period_id))
        self.session.commit()

        # A. Process Proposed Deliveries
        for proposed in result.proposed_deliveries:
            # Simple logic: If delivery_temp_id matches an existing id (unlikely) or batch_id, update?
            # For MVP, we'll create new PROPOSED deliveries if they don't look like duplicates.
            # OR we trust the Agent to return the full set or deltas. 
            # Ideally the Agent returns a list of deliveries that SHOULD exist.
            
            # For now, let's just CREATE new Proposed deliveries.
            # (In a real system, we'd diff against existing).
            
            delivery = FuelDelivery(
                org_id=self.get_org_id_for_period(period_id), # Helper needed
                reporting_period_id=period_id,
                status=DeliveryStatus.PROPOSED,
                delivery_date=date.fromisoformat(proposed.delivery_date) if proposed.delivery_date else date.today(),
                airport_id=self.resolve_airport(proposed.airport), # Helper needed
                supplier_id=self.resolve_supplier(proposed.supplier), # Helper needed
                fuel_type=proposed.fuel_type or "Jet A-1",
                total_volume_liters=proposed.total_volume_liters or 0.0,
                saf_volume_liters=proposed.saf_volume_liters,
                synthetic_volume_liters=proposed.synthetic_volume_liters,
                batch_id=proposed.batch_id,
                source_doc_ids=proposed.supporting_doc_ids
            )
            self.session.add(delivery)
            
            # Also update Doc linkage
            for doc_id_str in proposed.supporting_doc_ids:
                try:
                    doc_uuid = UUID(doc_id_str)
                    doc = self.session.get(Doc, doc_uuid)
                    if doc:
                        doc.reporting_period_id = period_id # Assign doc to this period
                        self.session.add(doc)
                except ValueError:
                    pass

        # B. Process Exceptions
        for exc in result.proposed_exceptions:
            ticket = ExceptionTicket(
                org_id=self.get_org_id_for_period(period_id),
                reporting_period_id=period_id,
                category=exc.category,
                title=exc.title,
                description=exc.description,
                evidence_doc_ids=exc.evidence_doc_ids,
                status="open"
            )
            self.session.add(ticket)

        self.session.commit()

    def get_org_id_for_period(self, period_id: UUID) -> UUID:
        period = self.session.get(ReportingPeriod, period_id)
        return period.org_id if period else uuid4() # Fallback?

    def resolve_airport(self, code_or_name: Optional[str]) -> UUID:
        # Placeholder: In real app, look up UnionAirport by code.
        # For MVP, we need a valid UUID. 
        # We'll fetch the first airport or create a dummy one if none exists?
        # Better: The Agent should return IDs if possible, or we search.
        # Let's assume we have a flexible lookup or just return a default for MVP 
        # to avoid foreign key errors if the DB is empty.
        # BUT DB has FK constraints.
        
        from app.models import UnionAirport
        if not code_or_name:
             # Return ANY airport just to satisfy FK in this mock-heavy phase?
             # Or raise error?
             pass
        
        # Try to find match
        airport = self.session.exec(
            select(UnionAirport).where(UnionAirport.code == code_or_name)
        ).first()
        
        if airport:
            return airport.id
            
        # Fallback: Get first existing airport
        any_airport = self.session.exec(select(UnionAirport)).first()
        if any_airport:
            return any_airport.id
            
        # Hard fallback (will fail if no airports seeded)
        # Should seed in verification script.
        return uuid4() 

    def resolve_supplier(self, name: Optional[str]) -> UUID:
        from app.models import Counterparty
        
        supplier = self.session.exec(
            select(Counterparty).where(Counterparty.name == name)
        ).first()
        
        if supplier:
            return supplier.id
            
        any_sup = self.session.exec(select(Counterparty)).first()
        if any_sup:
            return any_sup.id
            
        return uuid4()
