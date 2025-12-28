import requests

BASE_URL = "http://localhost:8000"

def test_doc_detail_contract():
    # 1. Get all docs to find a valid ID
    res = requests.get(f"{BASE_URL}/api/v1/docs/")
    assert res.status_code == 200
    docs = res.json()
    if not docs:
        print("No documents found to test contract. Skipping.")
        return
    
    doc_id = docs[0]['id']
    
    # 2. Test Detail Contract
    res = requests.get(f"{BASE_URL}/api/v1/docs/{doc_id}")
    assert res.status_code == 200
    data = res.json()
    
    # Critical Fields for Frontend
    assert "uploadDate" in data
    assert "fileUrl" in data
    assert "extractedFields" in data
    assert "evidenceSpans" in data
    assert isinstance(data["extractedFields"], list)
    assert isinstance(data["evidenceSpans"], dict)
    
    # 3. Test File Endpoint
    file_url = data["fileUrl"]
    res = requests.get(f"{BASE_URL}{file_url}")
    assert res.status_code == 200
    assert "content-type" in res.headers
    assert res.headers["content-type"] in ["application/pdf", "text/csv"]

if __name__ == "__main__":
    try:
        test_doc_detail_contract()
        print("API Contract Test: PASSED")
    except Exception as e:
        print(f"API Contract Test: FAILED - {e}")
        exit(1)
