"""Tool implementations backed by local mock files.

Read tools execute directly. Write tools only build a proposal. The actual
write happens in execute_*, which the approval gate calls after a human says yes.
"""

import csv
import json
import uuid
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from agent.config import SHEET_PATH, CALENDAR_PATH, OUTBOX_DIR
from agent.security import check_recipient, sanitize_untrusted


# ---------- read tools (run immediately) ----------

def read_sheet(status: str | None = None) -> dict:
    rows = []
    flagged_any = False
    with open(SHEET_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if status and row.get("status", "").lower() != status.lower():
                continue
            clean = {}
            for key, value in row.items():
                wrapped, flagged = sanitize_untrusted(value)
                clean[key] = wrapped
                flagged_any = flagged_any or flagged
            rows.append(clean)
    return {"rows": rows, "injection_suspected": flagged_any}


# ---------- write tools: propose only ----------

def propose_draft_email(to: str, subject: str, body: str) -> dict:
    check_recipient(to)  # fail early, before the human sees it
    return {"tool": "draft_email", "args": {"to": to, "subject": subject, "body": body},
            "summary": f"Draft email to {to}: {subject!r}"}


def propose_calendar_slot(title: str, start: str, end: str, attendee: str | None = None) -> dict:
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    if end_dt <= start_dt:
        raise ValueError("end must be after start")
    if attendee:
        check_recipient(attendee)
    args = {"title": title, "start": start, "end": end}
    if attendee:
        args["attendee"] = attendee
    return {"tool": "create_calendar_slot", "args": args,
            "summary": f"Calendar slot {title!r} {start} to {end}"}


# ---------- execute: only called by ApprovalGate.approve() ----------

def execute_draft_email(to: str, subject: str, body: str) -> str:
    """Writes a .eml file to the outbox. Never sends."""
    check_recipient(to)
    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
    msg = EmailMessage()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    path = OUTBOX_DIR / f"{uuid.uuid4().hex[:8]}.eml"
    path.write_bytes(bytes(msg))
    return str(path)


def execute_calendar_slot(title: str, start: str, end: str, attendee: str | None = None) -> str:
    data = {"events": []}
    if CALENDAR_PATH.exists():
        data = json.loads(CALENDAR_PATH.read_text(encoding="utf-8"))
    event = {"id": uuid.uuid4().hex[:8], "title": title, "start": start, "end": end}
    if attendee:
        event["attendee"] = attendee
    data["events"].append(event)
    CALENDAR_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return event["id"]
