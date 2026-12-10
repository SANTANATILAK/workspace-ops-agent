"""Approval gate: the only path from a proposal to a side effect.

Proposals are stored in memory with a random id. approve() re-validates the
arguments, then runs the matching execute_* function exactly once.
"""

import uuid
from dataclasses import dataclass, field

from agent import tools
from agent.schemas import validate_args
from agent.security import check_tool_allowed

_EXECUTORS = {
    "draft_email": tools.execute_draft_email,
    "create_calendar_slot": tools.execute_calendar_slot,
}


@dataclass
class Proposal:
    id: str
    tool: str
    args: dict
    summary: str
    status: str = "pending"  # pending | approved | rejected


@dataclass
class ApprovalGate:
    _proposals: dict[str, Proposal] = field(default_factory=dict)

    def add(self, proposal: dict) -> Proposal:
        check_tool_allowed(proposal["tool"])
        validate_args(proposal["tool"], proposal["args"])
        p = Proposal(id=uuid.uuid4().hex[:6], tool=proposal["tool"],
                     args=proposal["args"], summary=proposal["summary"])
        self._proposals[p.id] = p
        return p

    def pending(self) -> list[Proposal]:
        return [p for p in self._proposals.values() if p.status == "pending"]

    def approve(self, proposal_id: str) -> str:
        p = self._get_pending(proposal_id)
        # Re-validate at execution time, not only when proposed.
        check_tool_allowed(p.tool)
        validate_args(p.tool, p.args)
        result = _EXECUTORS[p.tool](**p.args)
        p.status = "approved"
        return result

    def reject(self, proposal_id: str) -> None:
        p = self._get_pending(proposal_id)
        p.status = "rejected"

    def _get_pending(self, proposal_id: str) -> Proposal:
        p = self._proposals.get(proposal_id)
        if p is None:
            raise KeyError(f"no proposal with id {proposal_id!r}")
        if p.status != "pending":
            raise ValueError(f"proposal {proposal_id} is already {p.status}")
        return p
