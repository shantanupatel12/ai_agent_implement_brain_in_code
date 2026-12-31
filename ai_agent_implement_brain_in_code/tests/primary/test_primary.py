from implement_brain_in_code.runner import run

def test_normal_path(make):
    r = run(make())
    assert [t["status"] for t in r["trace"]] == ["proposed", "completed"]
    assert r["evidence"] and r["correlation_id"] == "c1"

def test_missing_fact(make):
    r = run(make(facts={}))
    assert r["status"] == "needs_input" and r["metrics"]["tool_attempts"] == 0
