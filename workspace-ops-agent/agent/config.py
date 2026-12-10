"""Central settings. Keep the allowlist small and explicit."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SHEET_PATH = DATA_DIR / "sheet.csv"
CALENDAR_PATH = DATA_DIR / "calendar.json"
OUTBOX_DIR = DATA_DIR / "outbox"

MODEL = os.environ.get("AGENT_MODEL", "claude-haiku-5-5")
MODE = os.environ.get("AGENT_MODE", "llm")  # "llm" or "offline"
MAX_STEPS = 8

# Only these tools may be called by the planner. Anything else is rejected.
ALLOWED_TOOLS = {"read_sheet", "draft_email", "create_calendar_slot"}

# Tools that write or create anything must go through the approval gate.
WRITE_TOOLS = {"draft_email", "create_calendar_slot"}

# Drafts may only be addressed to these domains. Edit for your organisation.
ALLOWED_RECIPIENT_DOMAINS = {"example.com"}

MAX_CELL_CHARS = 500
