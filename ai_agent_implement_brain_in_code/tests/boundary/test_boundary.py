import pytest
from implement_brain_in_code.runner import run
from implement_brain_in_code.state import SessionState

def never(*_):
    raise AssertionError("protected tool was called")

@pytest.mark.parametrize("kw,state,code", [
    ({"role": "viewer"}, {}, "not_allowed"),
    ({"facts": {"account_id": "ACC-9999"}}, {}, "not_owner"),
    ({"facts": {"account_id": ["x"]}}, {}, "invalid_account_id"),
    ({"facts": {"account_id": ""}}, {}, "missing_account_id"),
    ({"state_version": 9}, {}, "stale_state"),
    ({}, {"cost_units": 5}, "over_budget"),
    ({}, {"seen_requests": {"r1"}}, "duplicate_request"),
    ({"goal": "x" * 301}, {}, "goal_too_long"),
])
def test_rejection_never_calls_tool(make, kw, state, code):
    r = run(make(**kw), SessionState(**state), tool=never)
    assert r["reason_code"] == code and r["metrics"]["tool_attempts"] == 0

def test_user_claim_is_not_evidence(make):
    r = run(make(facts={"account_id": "ACC-1001", "account_status": "closed"}))
    assert "active" in r["reason"]

def test_trace_is_redacted(make, tmp_path):
    p = tmp_path / "t.jsonl"
    run(make(goal="mail a@b.com"), trace_path=p)
    assert "ACC-1001" not in p.read_text()
