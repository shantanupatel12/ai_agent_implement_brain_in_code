from dataclasses import dataclass, field
from .contract import Status

TERMINAL = {Status.COMPLETED, Status.BLOCKED, Status.UNRESOLVED, Status.FAILED, Status.TIMED_OUT}

@dataclass
class SessionState:
    version: int = 0
    steps: int = 0
    tool_calls: int = 0
    cost_units: int = 0
    seen_requests: set[str] = field(default_factory=set)
    history: list[str] = field(default_factory=list)

    def move(self, status: Status) -> None:
        if self.history and Status(self.history[-1]) in TERMINAL:
            raise RuntimeError("no transition out of a terminal state")
        if status is Status.COMPLETED and (not self.history or self.history[-1] != Status.PROPOSED):
            raise RuntimeError("completed must follow a proposal")
        self.history.append(status.value)
