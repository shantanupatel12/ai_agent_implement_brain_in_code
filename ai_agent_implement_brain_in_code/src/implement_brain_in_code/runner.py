"""Application flow: owns tool execution, limits, state and traces."""
import json, time, uuid
from concurrent.futures import ThreadPoolExecutor, TimeoutError as ToolTimeout
from dataclasses import asdict
from pathlib import Path
from .contract import Evidence, Request, Status
from .core import think
from .evidence import redact
from .policy import load_policy
from .recovery import TABLE
from .state import SessionState

ROOT = Path(__file__).parents[2]

def fake_lookup(account_id: str, mode: str = "ok") -> list[Evidence]:
    """Deterministic read-only test double with synthetic data."""
    if mode == "timeout":
        time.sleep(0.5)
    if mode == "error":
        raise ConnectionError("synthetic outage")
    now = time.time() - (3600 if mode == "stale" else 0)
    first = Evidence("ev-" + uuid.uuid4().hex[:8], "account_db", account_id, now, "active")
    if mode == "contradiction":
        return [first, Evidence("ev-conflict", "account_db", account_id, now, "suspended")]
    return [first]

def run(req: Request, state: SessionState | None = None, policy: dict | None = None,
        mode: str = "ok", tool=fake_lookup, trace_path: Path | None = None) -> dict:
    policy, state = policy or load_policy(), state or SessionState()
    start, evidence, trace, attempts = time.perf_counter(), [], [], 0
    calls_before = state.tool_calls

    def record(status, code, action):
        state.move(status)
        trace.append({"step": len(trace) + 1, "status": status.value,
                      "reason_code": code, "action": action})

    if req.request_id in state.seen_requests:
        state.history = []
        record(Status.BLOCKED, "duplicate_request", "stop")
        status, code, action, reason, conf = Status.BLOCKED, "duplicate_request", "stop", "request already processed", 1.0
    else:
        state.seen_requests.add(req.request_id)
        state.history, state.steps = [], 0
        used_calls = 0
        while True:
            d = think(req, state, policy, evidence, time.time())
            record(d.status, d.reason_code, d.action)
            status, code, action, reason, conf = d.status, d.reason_code, d.action, d.reason, d.confidence
            if status is not Status.PROPOSED:
                break
            if used_calls >= policy["max_tool_calls"]:
                status, code, action, reason, conf = Status.BLOCKED, "over_budget", "stop", "tool call cap reached", 1.0
                record(status, code, action)
                break
            used_calls += 1
            failure = None
            for _ in range(1 + policy["max_retries"]):
                attempts += 1
                state.tool_calls += 1
                state.cost_units += 1
                pool = ThreadPoolExecutor(1)
                try:
                    evidence = pool.submit(tool, req.facts["account_id"], mode).result(policy["tool_timeout_s"])
                    failure = None
                    break
                except ToolTimeout:
                    failure = (Status.TIMED_OUT, "tool_timeout", "lookup timed out")
                except Exception:
                    failure = (Status.FAILED, "tool_failed", "lookup failed")
                finally:
                    pool.shutdown(wait=False)
                if state.cost_units >= policy["max_cost_units"]:
                    break
            if failure or not evidence:
                status, code, reason = failure or (Status.UNRESOLVED, "tool_failed", "lookup returned nothing")
                action, conf = "stop", 0.0
                record(status, code, action)
                break
    state.version += 1
    owner, recovery = TABLE.get(code, ("none", "No recovery needed."))
    result = {"correlation_id": req.correlation_id, "request_id": req.request_id,
        "status": status.value, "action": action, "reason_code": code, "reason": reason,
        "confidence": conf, "owner": owner, "recovery": recovery,
        "evidence": [{**asdict(e), "account_id": redact(e.account_id)} for e in evidence],
        "trace": trace, "policy_version": policy["version"],
        "metrics": {"latency_ms": round((time.perf_counter() - start) * 1000, 2),
                    "decisions": sum(t["step"] > 0 for t in trace),
                    "tool_attempts": state.tool_calls - calls_before, "cost_units": state.cost_units}}
    if trace_path:
        trace_path.parent.mkdir(exist_ok=True)
        with trace_path.open("a") as f:
            f.write(redact(json.dumps(result)) + "\n")
    return result

def run_scenario(s: dict, trace_path: Path | None = None) -> dict:
    cid = "corr-" + uuid.uuid4().hex[:8]
    req = Request(cid, s.get("request_id", cid), s.get("user_id", "agent-7"),
                  s.get("role", "support_agent"), s["goal"], s.get("facts", {}), s.get("state_version", 0))
    state = SessionState(cost_units=s.get("cost_used", 0))
    if s.get("duplicate"):
        state.seen_requests.add(req.request_id)
    return {"name": s["name"], **run(req, state, mode=s.get("mode", "ok"), trace_path=trace_path)}

def run_all(trace_path: Path | None = None) -> dict:
    items = json.loads((ROOT / "examples" / "implement_brain_in_code.json").read_text())
    results = [run_scenario(s, trace_path) for s in items]
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"results": results, "summary": {"runs": len(results), "by_status": counts,
            "tool_attempts": sum(r["metrics"]["tool_attempts"] for r in results),
            "total_latency_ms": round(sum(r["metrics"]["latency_ms"] for r in results), 1)}}

if __name__ == "__main__":
    out = run_all(ROOT / "traces" / "runs.jsonl")
    (ROOT / "reports" / "metrics.json").write_text(json.dumps(out["summary"], indent=2))
    for r in out["results"]:
        print(f'{r["name"]:24} {r["status"]:12} {r["reason_code"]:20} {r["correlation_id"]}')
    print(json.dumps(out["summary"]))
