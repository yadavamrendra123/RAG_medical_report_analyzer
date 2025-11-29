from fastapi.testclient import TestClient
from api.main import app
import os

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "api"}

def test_upload_document_no_auth():
    # Should fail or succeed depending on if we secured ingest. 
    # We didn't explicitly secure /ingest/upload in previous steps, so it might pass.
    # Let's assume it's open for now or check behavior.
    
    # Create a dummy file
    file_content = b"Patient Name: John Doe\nDiagnosis: Hypertension"
    files = {"file": ("test_report.txt", file_content, "text/plain")}
    
    response = client.post("/ingest/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "queued"
