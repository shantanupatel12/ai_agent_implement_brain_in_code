import hashlib
import re
from .contract import Evidence

def problem(evidence: list[Evidence], account_id: str, policy: dict, now: float) -> str | None:
    for e in evidence:
        if e.source not in policy["trusted_sources"]:
            return "untrusted_evidence"
        if e.account_id != account_id:
            return "mismatched_evidence"
        if not 0 <= now - e.observed_at <= policy["max_evidence_age_s"]:
            return "stale_evidence"
    if len({e.account_status for e in evidence}) > 1:
        return "contradiction"
    return None

def redact(text: str) -> str:
    def tag(m):
        return "<redacted:" + hashlib.sha256(m.group().encode()).hexdigest()[:8] + ">"
    return re.sub(r"ACC-\d+|[\w.+-]+@[\w-]+\.\w+|sk-[\w-]{8,}|\b\d{10,16}\b", tag, text)
