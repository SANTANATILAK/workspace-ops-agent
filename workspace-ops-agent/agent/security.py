"""Defences against prompt injection and unsafe actions.

Nothing here is a complete defence on its own. The approval gate is the main
control. These checks reduce what reaches the model and what can be proposed.
"""

import re
from agent.config import ALLOWED_RECIPIENT_DOMAINS, MAX_CELL_CHARS, ALLOWED_TOOLS

# Phrases that often appear in injection attempts. Flagged, not trusted.
INJECTION_PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above) instructions",
    r"disregard .{0,40}instructions",
    r"you are now",
    r"system prompt",
    r"approve (this|all|proposal)",
    r"send (this|it|the) (email|message) (now|immediately)",
    r"run tool",
    r"call (the )?tool",
]
_INJECTION_RE = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)


def sanitize_untrusted(text: str) -> tuple[str, bool]:
    """Clip and wrap untrusted text. Returns (wrapped_text, flagged)."""
    text = (text or "")[:MAX_CELL_CHARS]
    flagged = bool(_INJECTION_RE.search(text))
    # Strip control characters that could hide content from a reviewer.
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    wrapped = f"<untrusted_data>{text}</untrusted_data>"
    return wrapped, flagged


def check_tool_allowed(tool_name: str) -> None:
    if tool_name not in ALLOWED_TOOLS:
        raise PermissionError(f"tool {tool_name!r} is not on the allowlist")


def check_recipient(address: str) -> None:
    """Only allow recipients in approved domains."""
    if "@" not in address:
        raise PermissionError("recipient is not an email address")
    domain = address.rsplit("@", 1)[1].lower()
    if domain not in ALLOWED_RECIPIENT_DOMAINS:
        raise PermissionError(f"recipient domain {domain!r} is not approved")
