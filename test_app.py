import pytest
from fastapi.testclient import TestClient
import main

ITEM = {"title": "Lunch", "amount": 120, "category": "Food", "spent_on": "2026-12-01"}

@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB", str(tmp_path / "test.db"))
    main.init()

def account(name):
    client = TestClient(main.app)
    assert client.post("/api/register", json={"username": name, "password": "password123"}).status_code == 201
    return client

def test_login_required():
    assert TestClient(main.app).get("/api/expenses?month=2026-12").status_code == 401

def test_add_edit_delete():
    c = account("asha")
    item_id = c.post("/api/expenses", json=ITEM).json()["id"]
    assert c.put(f"/api/expenses/{item_id}", json={**ITEM, "amount": 150}).status_code == 200
    assert c.get("/api/expenses?month=2026-12").json()[0]["amount"] == 150
    assert c.delete(f"/api/expenses/{item_id}").status_code == 204

def test_users_cannot_touch_each_other():
    a, b = account("asha"), account("ravi")
    item_id = a.post("/api/expenses", json=ITEM).json()["id"]
    assert b.get("/api/expenses?month=2026-12").json() == []
    assert b.put(f"/api/expenses/{item_id}", json=ITEM).status_code == 404
    assert b.delete(f"/api/expenses/{item_id}").status_code == 404

def test_bad_amount_rejected():
    assert account("asha").post("/api/expenses", json={**ITEM, "amount": -5}).status_code == 422

def test_logout():
    c = account("asha")
    c.post("/api/logout")
    assert c.get("/api/me").status_code == 401
