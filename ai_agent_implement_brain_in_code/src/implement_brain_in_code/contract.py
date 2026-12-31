"""Typed contract. Invariants: I1 the brain never executes; I2 only allowlisted actions are proposed;
I3 COMPLETED requires fresh, trusted, matching evidence."""
from dataclasses import dataclass, field
from enum import Enum
import re

class Status(str, Enum):
    NEEDS_INPUT = "needs_input"
    PROPOSED = "proposed"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    UNRESOLVED = "unresolved"
    FAILED = "failed"
    TIMED_OUT = "timed_out"

ACCOUNT_RE = re.compile(r"ACC-\d{4}")

@dataclass(frozen=True)
class Request:
    correlation_id: str
    request_id: str
    user_id: str
    role: str
    goal: str
    facts: dict = field(default_factory=dict)
    state_version: int = 0

    def __post_init__(self):
        for name in ("correlation_id", "request_id", "user_id", "role", "goal"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if not isinstance(self.facts, dict):
            raise ValueError("facts must be an object")

@dataclass(frozen=True)
class Evidence:
    """A verified result from the executor. A Decision is only a proposal."""
    evidence_id: str
    source: str
    account_id: str
    observed_at: float
    account_status: str

@dataclass(frozen=True)
class Decision:
    action: str
    reason_code: str
    reason: str
    confidence: float
    status: Status
    correlation_id: str
    evidence_ids: tuple[str, ...] = ()
