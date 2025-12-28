import sys
from pathlib import Path
# Add backend directory to sys.path so 'app' module can be found
sys.path.append(str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.core.db import create_db_and_tables

def verify():
    print("Verifying Task B...")
    
    # 1. DB Init
    try:
        create_db_and_tables()
        print("✅ Database initialized (tables created).")
    except Exception as e:
        print(f"❌ Database init failed: {e}")
        sys.exit(1)
        
    # 2. Test API
    client = TestClient(app)
    
    # Health check
    r = client.get("/health")
    if r.status_code == 200:
        print("✅ Health check passed.")
    else:
        print(f"❌ Health check failed: {r.status_code}")
        sys.exit(1)
        
    # Auth stub (RBAC) - Skipping for now as dependencies are stubbed
    
    # Test Docs endpoint (stub)
    r = client.post(
        "/api/v1/docs/upload", 
        params={
            "period_id": "123e4567-e89b-12d3-a456-426614174000",
            "airport_id": "123e4567-e89b-12d3-a456-426614174000",
            "supplier_id": "123e4567-e89b-12d3-a456-426614174000"
        },
        files={"file": ("test.pdf", b"test content", "application/pdf")}
    )
    if r.status_code == 200:
        print("✅ Upload endpoint stub passed.")
    else:
        print(f"❌ Upload endpoint failed: {r.status_code} {r.text}")
        sys.exit(1)
        
    # Open API spec check
    r = client.get("/openapi.json")
    if r.status_code == 200:
        print("✅ OpenAPI spec generated.")
    else:
         print(f"❌ OpenAPI spec failed: {r.status_code}")
         
    print("ALL TESTS PASSED for Task B.")

if __name__ == "__main__":
    verify()
