import os
import hashlib
import hmac
import json
from datetime import datetime, timezone
from fastapi import FastAPI, Request
print("### RUNNING NEW APP.PY WITH LOGGING ###")

app = FastAPI()
ZOOM_WEBHOOK_SECRET = os.getenv("ZOOM_WEBHOOK_SECRET", "")

def utc_iso():
    return datetime.now(timezone.utc).isoformat()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/zoom/webhook")
async def zoom_webhook(req: Request):
    body = await req.json()
    event = body.get("event")
    payload = body.get("payload", {})

    # 1) Zoom URL validation challenge
    if event == "endpoint.url_validation":
        plain_token = payload["plainToken"]
        encrypted_token = hmac.new(
            ZOOM_WEBHOOK_SECRET.encode("utf-8"),
            plain_token.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return {"plainToken": plain_token, "encryptedToken": encrypted_token}

    # 2) Log incoming events (this is what you need now)
    obj = payload.get("object", {}) if isinstance(payload, dict) else {}
    meeting_id = obj.get("id")
    meeting_uuid = obj.get("uuid")

    print("\n--- ZOOM WEBHOOK ---")
    print("Time:", utc_iso())
    print("Event:", event)
    print("Meeting ID:", meeting_id)
    print("Meeting UUID:", meeting_uuid)

    # Optional: print full body if needed
    # print(json.dumps(body, indent=2))

    return {"ok": True}
