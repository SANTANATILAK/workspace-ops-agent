import pytest

from agent import tools
from agent.gate import ApprovalGate


@pytest.fixture(autouse=True)
def isolated_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "OUTBOX_DIR", tmp_path / "outbox")
    monkeypatch.setattr(tools, "CALENDAR_PATH", tmp_path / "calendar.json")
    return tmp_path


def _email_proposal(to="alice@example.com"):
    return tools.propose_draft_email(to=to, subject="Hi", body="Hello")


def test_proposal_does_not_write_anything(isolated_paths):
    gate = ApprovalGate()
    gate.add(_email_proposal())
    assert not (isolated_paths / "outbox").exists()


def test_approve_executes_once(isolated_paths):
    gate = ApprovalGate()
    p = gate.add(_email_proposal())
    path = gate.approve(p.id)
    assert path.endswith(".eml")
    with pytest.raises(ValueError):
        gate.approve(p.id)  # second approval must fail


def test_reject_never_executes(isolated_paths):
    gate = ApprovalGate()
    p = gate.add(_email_proposal())
    gate.reject(p.id)
    assert not (isolated_paths / "outbox").exists()
    with pytest.raises(ValueError):
        gate.approve(p.id)


def test_unknown_id_is_an_error():
    with pytest.raises(KeyError):
        ApprovalGate().approve("nope")


def test_disallowed_tool_is_refused():
    gate = ApprovalGate()
    with pytest.raises(PermissionError):
        gate.add({"tool": "send_email_now", "args": {}, "summary": "x"})


def test_bad_args_refused_at_proposal_time():
    gate = ApprovalGate()
    with pytest.raises(Exception):
        gate.add({"tool": "draft_email",
                  "args": {"to": "alice@example.com", "subject": "", "body": "x"},
                  "summary": "x"})


def test_recipient_outside_allowlist_refused():
    with pytest.raises(PermissionError):
        tools.propose_draft_email(to="attacker@evil.test", subject="s", body="b")


def test_calendar_slot_creates_event_on_approve(isolated_paths):
    gate = ApprovalGate()
    p = gate.add(tools.propose_calendar_slot(
        title="Sync", start="2026-12-15T10:00:00", end="2026-12-15T10:30:00"))
    assert not (isolated_paths / "calendar.json").exists()
    gate.approve(p.id)
    assert (isolated_paths / "calendar.json").exists()
