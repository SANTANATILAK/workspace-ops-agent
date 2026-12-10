"""Interactive command line.

Commands:
  <request>        ask the agent something
  approve <id>     run a pending proposal
  reject <id>      discard a pending proposal
  pending          list pending proposals
  quit             exit
"""

from agent.agent import WorkspaceAgent
from agent.config import MODE
from agent.planner import LLMPlanner, ScriptedPlanner


def main() -> None:
    planner = ScriptedPlanner() if MODE == "offline" else LLMPlanner()
    agent = WorkspaceAgent(planner)
    print(f"Workspace agent ({MODE} mode). Type 'quit' to exit.")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        if line == "quit":
            break
        if line == "pending":
            for p in agent.gate.pending():
                print(f"  [{p.id}] {p.summary}")
            continue
        if line.startswith("approve "):
            print(_safe(agent.approve, line.split(maxsplit=1)[1]))
            continue
        if line.startswith("reject "):
            print(_safe(agent.reject, line.split(maxsplit=1)[1]))
            continue
        for msg in agent.handle(line):
            print(" ", msg)


def _safe(fn, arg: str) -> str:
    try:
        return fn(arg)
    except (KeyError, ValueError, PermissionError) as exc:
        return f"Error: {exc}"


if __name__ == "__main__":
    main()
