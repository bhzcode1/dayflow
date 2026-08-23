from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

response = client.get("/dashboard/stats")
print("Status code:", response.status_code)
print("Response:", response.json())
