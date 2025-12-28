from fastapi import APIRouter, Depends, HTTPException
from typing import List
from uuid import UUID
from sqlmodel import Session, select
from app import schemas
from app.core.db import get_session
from app.models import FuelDelivery, ExceptionTicket
from app.services.reconciliation import ReconciliationService

router = APIRouter()

@router.get("/", response_model=List[schemas.DeliveryOut])
def list_deliveries(period_id: UUID = None, session: Session = Depends(get_session)):
    from app.models import UnionAirport, Counterparty
    query = (
        select(FuelDelivery, UnionAirport.name.label("airport_name"), Counterparty.name.label("supplier_name"))
        .join(UnionAirport, FuelDelivery.airport_id == UnionAirport.id)
        .join(Counterparty, FuelDelivery.supplier_id == Counterparty.id)
    )
    if period_id:
        query = query.where(FuelDelivery.reporting_period_id == period_id)
    
    results = session.exec(query).all()
    
    out = []
    for row in results:
        # results might be a list of tuples depending on select()
        delivery, airport_name, supplier_name = row
        out.append({
            "id": delivery.id,
            "date": delivery.delivery_date,
            "airport": airport_name,
            "supplier": supplier_name,
            "totalVolume": delivery.total_volume_liters,
            "safVolume": delivery.saf_volume_liters,
            "syntheticVolume": delivery.synthetic_volume_liters,
            "batchId": delivery.batch_id,
            "status": delivery.status,
            "linkedDocumentIds": delivery.source_doc_ids,
            "linkedCertificateIds": []
        })
    return out

@router.post("/reconcile")
def trigger_reconciliation(period_id: UUID, session: Session = Depends(get_session)):
    # In a real app, this would be a background task.
    # For MVP, we run it synchronously.
    service = ReconciliationService(session)
    try:
        result = service.reconcile_period(period_id)
        return {
            "status": "success", 
            "message": "Reconciliation completed",
            "proposed_deliveries_count": len(result.proposed_deliveries),
            "exceptions_count": len(result.proposed_exceptions)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
