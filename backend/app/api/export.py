from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from sqlmodel import Session
from app.core.db import get_session
from app.services.audit_pack import AuditPackService, ExportBlockedError
from app import schemas

router = APIRouter()

@router.post("/audit-pack", response_model=schemas.ExportOut)
def generate_audit_pack(run_id: UUID, user_id: UUID, session: Session = Depends(get_session)):
    service = AuditPackService(session)
    try:
        result = service.generate_audit_pack(run_id, user_id)
        return {
            "allowed": True,
            "downloadUrl": result["pdf_path"],
            "evidenceIndexUrl": result["json_path"],
            "generated_at": None
        }
    except ExportBlockedError as e:
        # Map blockers to the Expected schema
        blockers = []
        for b in e.blockers:
            blockers.append({
                "reason": b.get("reason", "Unknown blocker"),
                "fixSuggestion": b.get("fix_suggestion", "Please contact support.")
            })
        return {
            "allowed": False,
            "blockers": blockers
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
