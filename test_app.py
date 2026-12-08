from app import app

def test_health_endpoint():
    client = app.test_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_add_expense_missing_fields():
    client = app.test_client()
    response = client.post("/api/expenses", json={"title": "Coffee"})
    assert response.status_code == 400
    assert "error" in response.get_json()
