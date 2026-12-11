# workspace-ops-agent
Tool-Using Agent for Workspace Ops
An LLM agent that performs real workspace actions (read a sheet, draft an email, create a calendar slot) with a human-approval gate: nothing is sent or written until a person explicitly approves it.

The integrations are local mocks (a CSV "sheet", an outbox folder, a JSON calendar) so the project runs with no Google credentials. The tool layer is written so real APIs can replace the mocks later.

Features
Three tools: read_sheet, draft_email, create_calendar_slot
Every side-effecting action becomes a proposal that waits in a queue
Proposals run only after approve <id>; reject <id> discards them
Tool outputs are treated as untrusted data, never as instructions
Action allowlist, JSON-schema argument validation, and recipient/domain checks
Test suite covering the approval gate and prompt-injection cases
Quick start
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here   # only needed for the live LLM mode
python -m agent.cli                       # interactive mode
python -m pytest -q                       # run tests (no API key needed)
Set AGENT_MODE=offline to run with a deterministic scripted planner instead of the LLM. The demo script uses this mode.

Usage
> Read the sheet and draft a follow-up to anyone with status "pending"
agent proposes:
  [1] draft_email  to=alice@example.com  subject="Following up"
  [2] draft_email  to=bob@example.com    subject="Following up"
> approve 1
> reject 2
Read-only tools (read_sheet) run immediately. Anything that writes, sends, or creates events needs approval.

Project layout
agent/
  config.py        settings and the action allowlist
  tools.py         tool implementations (mock backends)
  schemas.py       JSON schemas used to validate tool arguments
  gate.py          approval queue (the only path to side effects)
  security.py      output sanitising, recipient checks, injection markers
  planner.py       LLM planner and offline scripted planner
  agent.py         the main loop tying planner, tools, and gate together
  cli.py           interactive command line
data/
  sheet.csv        sample sheet (includes one injected row for testing)
  calendar.json    mock calendar store
  outbox/          drafted emails are written here, never sent
tests/
  test_gate.py
  test_security.py
  test_agent.py
THREAT_MODEL.md    threats, mitigations, and known gaps
DEMO_SCRIPT.md (in the parent folder, separate from the code)
Design
Read tools are cheap, write tools are gated. read_sheet returns data immediately. draft_email and create_calendar_slot only create proposals.
The gate is the intended write path. Write tools expose propose_* functions that only build a proposal. The execute_* functions are called only from ApprovalGate.approve() by convention; nothing enforces this at the language level, so keep it in mind during review.
Drafts, not sends. draft_email writes a .eml file to data/outbox/. No SMTP code exists in this project.
Untrusted content stays data. Sheet cells are wrapped in delimiters and labelled as data before reaching the model. Instructions found inside them are not followed.
Limitations
Mock backends only. Real Google Sheets, Gmail, and Calendar integration is not included.
The LLM planner has not been evaluated against a large injection test set. See THREAT_MODEL.md.
Single user, single process, no persistence of the approval queue between runs.
Requirements
Python 3.10+
anthropic (live mode only)
pytest (tests)


## Browser demo (post-submission upgrade)

[Website source](https://github.com/SANTANATILAK/workspace-ops-agent/blob/main/docs/index.html) · [GitHub Pages demo (requires activation)](https://santanatilak.github.io/workspace-ops-agent/)

Open `docs/index.html` locally, or enable GitHub Pages in Settings → Pages → Deploy from a branch → main → /docs. The browser sandbox uses a deterministic planner and simulated outputs, not the Python LLM backend or real Google APIs. It adds persistent browser-local approvals, audit export, strict sample CSV validation and explicit approval/rejection. Storage is not tamper-proof or shared across users; use synthetic data only. This is a post-submission addition, not part of the original assessment snapshot. Production use still requires authenticated server-side authorization, durable transactional storage, real API integrations and integration testing.
