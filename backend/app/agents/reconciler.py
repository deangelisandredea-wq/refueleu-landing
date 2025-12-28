import os
import json
from uuid import UUID
from typing import List, Dict, Any
from app.agents.core import BaseAgent
from app.agents import schemas

MOCK_AI = os.environ.get("MOCK_AI", "0") == "1"

class ReconcilerAgent(BaseAgent):
    def predict(
        self, 
        period_id: UUID, 
        validated_extractions: List[Dict[str, Any]], 
        existing_deliveries: List[Dict[str, Any]]
    ) -> schemas.ReconciliationResult:
        
        # MOCK_AI mode: bypass OpenAI, create mock deliveries from extractions
        if MOCK_AI or not self.client:
            return self._mock_reconcile(period_id, validated_extractions)
        
        sys_prompt = (
            "You are ReconcilerAgent. Return ONLY JSON.\n"
            "Propose normalized deliveries. If matching is ambiguous, create proposed_exceptions instead of guessing."
        )
        # Prepare lightweight payload (avoid full text, just extracted data)
        # Assuming validated_extractions contains: {doc_id, extracted_data}
        
        user_prompt = json.dumps({
            "period_id": str(period_id),
            "validated_extractions": validated_extractions,
            "existing_deliveries": existing_deliveries
        })
        
        return self.run(sys_prompt, user_prompt, schemas.ReconciliationResult)

    def _mock_reconcile(
        self, 
        period_id: UUID, 
        validated_extractions: List[Dict[str, Any]]
    ) -> schemas.ReconciliationResult:
        """
        Create mock deliveries directly from extraction data without AI.
        This is deterministic for the Golden Demo.
        """
        # Collect ALL doc IDs in the period for the demo delivery
        all_doc_ids = [str(ext["doc_id"]) for ext in validated_extractions if "doc_id" in ext]
        
        proposed_deliveries = []
        
        # In mock mode, we just bundle all docs into 1-2 deliveries for the demo
        if validated_extractions:
            # Create a main delivery that links to ALL docs (to ensure QA checks everything)
            main_ext = validated_extractions[0]
            data = main_ext.get("extracted_data", {}) or {}
            document_data = data.get("document", {}) or {}
            delivery_data = data.get("delivery", {}) or {}
            
            proposed_deliveries.append(schemas.ProposedDelivery(
                delivery_temp_id=f"demo-delivery-{str(period_id)[:4]}",
                airport=document_data.get("airport") or "LHR",
                supplier=document_data.get("supplier") or "Demo Supplier",
                delivery_date=document_data.get("issue_date") or "2024-10-15",
                fuel_type="Jet A-1",
                total_volume_liters=50000.0,
                saf_volume_liters=15000.0,
                synthetic_volume_liters=0.0,
                batch_id="BATCH-B-99",
                supporting_doc_ids=all_doc_ids, # Link everything!
                confidence=1.0
            ))
        
        return schemas.ReconciliationResult(
            period_id=period_id,
            proposed_deliveries=proposed_deliveries,
            proposed_exceptions=[]
        )
