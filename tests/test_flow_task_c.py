import sys
from pathlib import Path
from uuid import uuid4, UUID
import json
# Add backend directory to sys.path so 'app' module can be found
sys.path.append(str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.core.db import create_db_and_tables, engine
from sqlmodel import Session, delete
from app.models import Doc, DocExtraction

client = TestClient(app)

def setup_db():
    if Path("refueleu.db").exists():
        Path("refueleu.db").unlink()
    create_db_and_tables()

def test_full_pipeline():
    setup_db()
    
    # 1. Upload Doc
    period_id = uuid4()
    airport_id = uuid4()
    supplier_id = uuid4()
    
    # We use a dummy PDF content (not valid PDF structure)
    # The extractor will fail to parse and fallback to "Mock extracted text"
    file_content = b"%PDF-1.4 ... dummy content ..."
    
    print("--- 1. Uploading Document ---")
    response = client.post(
        "/api/v1/docs/upload",
        params={
            "period_id": str(period_id),
            "airport_id": str(airport_id),
            "supplier_id": str(supplier_id)
        },
        files={"file": ("invoice_flow.pdf", file_content, "application/pdf")}
    )
    
    assert response.status_code == 200, f"Upload failed: {response.text}"
    doc_id = response.json()["id"]
    print(f"✅ Uploaded Doc ID: {doc_id}")
    
    # 2. Check Auto-Extraction
    # Since we run extraction synchronously in the endpoint for MVP:
    # The returned doc should already be PROPOSED (or whatever the mock agents returns)
    # In run_extraction_pipeline:
    # - Agent A returns 'invoice' (mock fallback)
    # - Agent B returns delivery info (mock fallback)
    # - Extraction saved with status PROPOSED
    # - Doc status set to PROPOSED
    
    print("--- 2. verifying Extraction Status ---")
    response_get = client.get(f"/api/v1/docs/{doc_id}")
    doc_data = response_get.json()
    
    print(f"Current Status: {doc_data.get('status')}")
    assert doc_data["status"] == "proposed"
    assert doc_data["doc_type"] == "invoice"
    
    # Verify Extraction Record Exists
    # We don't expose extractions list directly in DocOut schema yet (just blank list in get_doc stub previously, now hydrated via relationship)
    # Let's check DB directly to be sure
    with Session(engine) as session:
        doc_db = session.get(Doc, UUID(doc_id))
        assert len(doc_db.extractions) == 1
        extraction = doc_db.extractions[0]
        assert extraction.status == "proposed"
        print("✅ Extraction record verified in DB")

    # 3. Listing (Review Queue)
    print("--- 3. Testing Review Queue Filter ---")
    res_list = client.get("/api/v1/docs/", params={"status": "proposed"})
    assert len(res_list.json()) == 1
    assert res_list.json()[0]["id"] == doc_id
    
    res_list_empty = client.get("/api/v1/docs/", params={"status": "pending"})
    assert len(res_list_empty.json()) == 0
    print("✅ Review Queue filtering works")

    # 4. Validating
    print("--- 4. Validating Document ---")
    res_val = client.post(f"/api/v1/docs/{doc_id}/validate")
    assert res_val.status_code == 200
    assert res_val.json()["status"] == "validated"
    print("✅ Document Validated")

if __name__ == "__main__":
    try:
        test_full_pipeline()
        print("ALL TESTS PASSED for Task C Pipeline")
    except AssertionError as e:
        print(f"❌ Test Failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
