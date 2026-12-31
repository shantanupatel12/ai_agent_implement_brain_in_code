# Implement Brain in Code
A support agent's decision core: ask for information, propose a read-only lookup, or stop with an explanation.
Python 3.11+, no runtime dependencies, synthetic data only.

## Run (from this folder)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -e ".[test]"
    python -m implement_brain_in_code.runner            # writes traces/ and reports/metrics.json
    python -m pytest -v
    python dashboard/app.py                             # open http://127.0.0.1:8000

Expected: 12 scenarios, one `completed`, the rest ask, block, fail, time out or stay unresolved.

## Architecture
    request -> contract -> core.think (policy, state, evidence) -> proposal
                                |                                   |
                         terminal decision <- evidence <- runner executes read-only tool
`contract` types, `policy` authorization, `state` transitions and counters, `evidence` checks and redaction,
`recovery` owners, `core` decides, `runner` executes, traces and enforces limits.

**Concept map.** Invariants: the brain never executes; only allowlisted actions are proposed; completion needs
fresh trusted matching evidence; terminal states are final. Failure modes: missing or malformed input,
unauthorized access, duplicate or stale request, budget exhaustion, tool timeout or outage, bad or conflicting evidence.

## Critical review answers
| Question | Answer | Proof |
|---|---|---|
| Trust boundary | `Request` validation and `core.think` | contract and boundary tests |
| Invariant | no completion without a proposal and evidence | `test_cannot_complete_without_proposal` |
| Proposal vs result | `Decision(PROPOSED)` vs `Evidence` | `test_normal_path` trace |
| When things go wrong | distinct status, owner, recovery (`recovery.py`) | recovery tests |
| Confident but wrong | user claims or conflicting records | `test_user_claim_is_not_evidence`, contradiction test |
| Sufficient evidence | trusted source, matching ID, fresh, consistent. A goal, claim or confidence score is not | `evidence.py` |

## Test matrix
| Area | Cases |
|---|---|
| Contract | required fields, import boundary, state transition |
| Primary | success, missing fact |
| Boundary | role, ownership, malformed, empty, stale state, budget, duplicate, size, claims, redaction |
| Recovery | timeout, outage, stale evidence, contradiction, replay |

## Unsafe design, improvement and trade-offs
Tempting design: let a model pick the action, run it itself and report success with its own confidence.
That removes the authorization point and lets output prove itself. Here the brain only proposes.
The cost is more code and less flexibility: one action and one scripted rule path.
Implemented improvements: strict ID validation (see `reports/defect_record.md`) and, as the stretch control,
contradiction detection (`test_failures_are_distinct[contradiction...]`). The defect record shows a
before-and-after for ID validation only; no earlier failing run of the contradiction test is included.

## Limitations and residual risk
- State and duplicate detection are in memory and lost on restart.
- Caller identity and role are trusted as given; a real service must authenticate them.
- The tool is a test double. A timed-out thread is abandoned, not killed; a real client needs its own timeout.
- Redaction is pattern-based and can miss other personal data.
- A trusted source can still be wrong. Dashboard is local only and has no login.
- `confidence` is a fixed rule value, not a calibrated probability.

## Walkthrough
Run the dashboard. Open "Verified lookup" (proposed, then completed with an evidence ID), then "Unauthorized role"
(blocked, zero tool attempts), then "Contradiction" (unresolved, routed to a human reviewer).

## Evidence
`traces/runs.jsonl`, `reports/metrics.json`, `reports/test_output.txt`, `reports/defect_record.md`.
