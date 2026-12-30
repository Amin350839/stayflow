import os
os.environ["WEBHOOK_SECRET"] = "test"
for k in ("SUPABASE_URL", "OPENAI_API_KEY"):
    os.environ.pop(k, None)
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)
H = {"X-Webhook-Secret": "test"}
B = {"external_id": "b1", "property_name": "Lac Studio", "guest_name": "Sara",
     "check_in": "2027-01-10", "check_out": "2027-01-13"}

def post(**kw):
    return c.post("/webhooks/bookings", json={**B, **kw}, headers=H)

def test_redelivery_does_not_duplicate():
    post(); r = post()
    assert r.json()["cleaning_task"]["scheduled_for"] == "2027-01-13"
    assert len(c.get("/cleaning-tasks", headers=H).json()) == 1

def test_cancellation():
    r = post(status="cancelled").json()
    assert r["cleaning_task"]["status"] == "cancelled" and r["checkin_draft"] is None

def test_rejects_bad_input():
    assert post(check_out="2027-01-09").status_code == 422
    assert c.post("/webhooks/bookings", json=B).status_code == 401
