import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import database

# Override the database name to use a test database
database.DB_NAME = "test_medstock.db"

@pytest.fixture(autouse=True)
def setup_and_teardown():
    # Runs BEFORE each test — create fresh tables
    database.init_db()
    yield
    # Runs AFTER each test — wipe the test database
    import os
    if os.path.exists("test_medstock.db"):
        os.remove("test_medstock.db")

client = TestClient(app)


# Test 1: Health check
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# Test 2: Adding a medicine works
def test_add_medicine():
    payload = {
        "name": "Paracetamol",
        "batch_number": "BATCH001",
        "quantity": 100,
        "expiry_date": "2027-01-01"
    }
    response = client.post("/medicine", json=payload)
    assert response.status_code == 201
    assert response.json()["message"] == "Medicine added successfully"


# Test 3: Added medicine appears in inventory
def test_get_medicines():
    # First add one
    client.post("/medicine", json={
        "name": "Ibuprofen",
        "batch_number": "BATCH002",
        "quantity": 50,
        "expiry_date": "2027-06-01"
    })
    response = client.get("/medicines")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Ibuprofen"


# Test 4: Critical alert for medicine expiring within 7 days
def test_alert_critical():
    from datetime import date, timedelta
    expiry = (date.today() + timedelta(days=3)).strftime("%Y-%m-%d")
    client.post("/medicine", json={
        "name": "Aspirin",
        "batch_number": "BATCH003",
        "quantity": 20,
        "expiry_date": expiry
    })
    response = client.get("/alerts")
    assert response.status_code == 200
    assert len(response.json()["critical"]) == 1
    assert response.json()["critical"][0]["name"] == "Aspirin"


# Test 5: Warning alert for medicine expiring within 30 days
def test_alert_warning():
    from datetime import date, timedelta
    expiry = (date.today() + timedelta(days=20)).strftime("%Y-%m-%d")
    client.post("/medicine", json={
        "name": "Metformin",
        "batch_number": "BATCH004",
        "quantity": 30,
        "expiry_date": expiry
    })
    response = client.get("/alerts")
    assert response.status_code == 200
    assert len(response.json()["warning"]) == 1


# Test 6: Expired medicine appears in waste report
def test_waste_report():
    client.post("/medicine", json={
        "name": "OldMed",
        "batch_number": "BATCH005",
        "quantity": 10,
        "expiry_date": "2022-01-01"
    })
    response = client.get("/waste-report")
    assert response.status_code == 200
    assert response.json()["total_expired_items"] == 1
    assert response.json()["expired_medicines"][0]["name"] == "OldMed"