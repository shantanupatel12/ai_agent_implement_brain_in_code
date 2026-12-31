import pytest
from implement_brain_in_code.runner import run
from implement_brain_in_code.state import SessionState

@pytest.mark.parametrize("mode,status,code", [
    ("timeout", "timed_out", "tool_timeout"), ("error", "failed", "tool_failed"),
    ("stale", "unresolved", "stale_evidence"), ("contradiction", "unresolved", "contradiction")])
def test_failures_are_distinct(make, mode, status, code):
    r = run(make(), mode=mode)
    assert (r["status"], r["reason_code"]) == (status, code) and r["owner"] != "none"

def test_replay_then_new_request(make):
    s = SessionState()
    assert run(make(), s)["status"] == "completed"
    assert run(make(state_version=1), s)["reason_code"] == "duplicate_request"
    assert run(make(request_id="r2", state_version=2), s)["status"] == "completed"
