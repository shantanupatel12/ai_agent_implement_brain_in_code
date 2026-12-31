"""The brain: decides only. It imports no tool, network or storage module."""
from .contract import ACCOUNT_RE, Decision, Evidence, Request, Status
from .evidence import problem
from .policy import may_use, owns
from .state import SessionState

ACTION = "lookup_account"

def think(req: Request, state: SessionState, policy: dict,
          evidence: list[Evidence], now: float) -> Decision:
    def out(action, code, reason, status, confidence=1.0):
        return Decision(action, code, reason, confidence, status, req.correlation_id,
                        tuple(e.evidence_id for e in evidence))

    def block(code, reason):
        return out("stop", code, reason, Status.BLOCKED)

    state.steps += 1
    if state.steps > policy["max_steps"] or state.cost_units >= policy["max_cost_units"]:
        return block("over_budget", "step or cost budget is exhausted")
    if req.state_version != state.version:
        return block("stale_state", "request was built on an old state version")
    if len(req.goal) > policy["max_goal_chars"]:
        return block("goal_too_long", "goal exceeds the size limit")
    account = req.facts.get("account_id")
    if account is None or account == "":
        return out("ask_for_account_id", "missing_account_id",
                   "required fact is missing", Status.NEEDS_INPUT)
    if not isinstance(account, str) or not ACCOUNT_RE.fullmatch(account):
        return out("ask_for_account_id", "invalid_account_id",
                   "account ID is malformed", Status.NEEDS_INPUT)
    if not may_use(policy, req.role, ACTION):
        return block("not_allowed", "candidate action is not allowed for this role")
    if not owns(policy, req.user_id, account):
        return block("not_owner", "account is outside the caller's scope")
    if not evidence:
        return out(ACTION, "need_evidence", "read-only evidence is needed", Status.PROPOSED, 0.8)
    issue = problem(evidence, account, policy, now)
    if issue:
        return out("stop", issue, "evidence cannot be relied on: " + issue, Status.UNRESOLVED, 0.0)
    return out("stop_with_explanation", "verified",
               f"verified account status is {evidence[0].account_status}", Status.COMPLETED)
