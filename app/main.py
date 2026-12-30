import os, secrets
from datetime import date
from typing import Literal
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, model_validator
from .store import get_store
from .messages import draft_checkin

app = FastAPI(title="StayFlow")
store = get_store()

class Booking(BaseModel):
    external_id: str = Field(min_length=1, max_length=100)
    property_name: str = Field(min_length=1, max_length=200)
    guest_name: str = Field(min_length=1, max_length=100)
    check_in: date
    check_out: date
    language: Literal["en", "fr", "ar"] = "en"
    status: Literal["confirmed", "cancelled"] = "confirmed"

    @model_validator(mode="after")
    def dates_in_order(self):
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        return self

def authorize(key: str):
    expected = os.getenv("WEBHOOK_SECRET")
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "invalid webhook secret")

@app.post("/webhooks/bookings")
def on_booking(b: Booking, x_webhook_secret: str = Header("")):
    """Idempotent: redelivering the same event never duplicates work."""
    authorize(x_webhook_secret)
    store.upsert("bookings", "external_id", b.model_dump(mode="json"))
    cancelled = b.status == "cancelled"
    task = {"booking_id": b.external_id, "scheduled_for": b.check_out.isoformat(),
            "status": "cancelled" if cancelled else "scheduled"}
    store.upsert("cleaning_tasks", "booking_id", task)
    message = None if cancelled else draft_checkin(b)
    return {"cleaning_task": task, "checkin_draft": message}

@app.get("/cleaning-tasks")
def tasks(x_webhook_secret: str = Header("")):
    authorize(x_webhook_secret)
    return store.all("cleaning_tasks")

@app.get("/health")
def health():
    return {"ok": True}
