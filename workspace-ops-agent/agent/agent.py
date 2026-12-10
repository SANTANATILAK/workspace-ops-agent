"""Main loop: plan -> run read tools -> queue write proposals -> wait for approval."""

import json

from agent import tools
from agent.config import MAX_STEPS, ALLOWED_TOOLS, WRITE_TOOLS
from agent.gate import ApprovalGate
from agent.security import check_tool_allowed


class WorkspaceAgent:
    def __init__(self, planner, gate: ApprovalGate | None = None):
        self.planner = planner
        self.gate = gate or ApprovalGate()

    def handle(self, user_request: str) -> list[str]:
        """Return human-readable messages describing what happened."""
        messages: list[str] = []
        observations: list[str] = []

        for _ in range(MAX_STEPS):
            calls = self.planner.plan(user_request, observations)
            if not calls:
                break
            for call in calls:
                try:
                    check_tool_allowed(call["tool"])
                except PermissionError as exc:
                    messages.append(f"Blocked: {exc}")
                    continue

                if call["tool"] in WRITE_TOOLS:
                    try:
                        prop = self.gate.add(self._build_proposal(call))
                    except (ValueError, PermissionError) as exc:
                        messages.append(f"Rejected proposal: {exc}")
                        continue
                    messages.append(f"[{prop.id}] proposed: {prop.summary}  (approve {prop.id} / reject {prop.id})")
                else:
                    result = self._run_read(call)
                    observations.append(result)
                    data = json.loads(result) if result else {}
                    rows = data.get("rows", [])
                    messages.append(f"Read {len(rows)} row(s) matching {call['args'] or 'all'}")
                    if data.get("injection_suspected"):
                        messages.append("Note: a sheet cell contains instruction-like text. It was treated as data.")
        return messages

    def _run_read(self, call: dict) -> str:
        if call["tool"] == "read_sheet":
            return json.dumps(tools.read_sheet(**call["args"]))
        return ""

    def _build_proposal(self, call: dict) -> dict:
        if call["tool"] == "draft_email":
            return tools.propose_draft_email(**call["args"])
        if call["tool"] == "create_calendar_slot":
            return tools.propose_calendar_slot(**call["args"])
        raise PermissionError(f"no proposer for {call['tool']!r}")

    def approve(self, proposal_id: str) -> str:
        return f"Executed: {self.gate.approve(proposal_id)}"

    def reject(self, proposal_id: str) -> str:
        self.gate.reject(proposal_id)
        return f"Rejected {proposal_id}"
