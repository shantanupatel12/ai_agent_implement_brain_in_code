"""Failure class -> (owner, recovery path)."""
TABLE = {
 "missing_account_id": ("requester", "Send the account ID in ACC-0000 form."),
 "invalid_account_id": ("requester", "Correct the account ID and resubmit."),
 "goal_too_long": ("requester", "Shorten the goal."),
 "not_allowed": ("policy owner", "Request a role that permits this read."),
 "not_owner": ("policy owner", "Route to the assigned agent."),
 "duplicate_request": ("caller", "Use a new request ID for new work."),
 "stale_state": ("caller", "Reload state, then retry."),
 "over_budget": ("operator", "Review usage before opening a new session."),
 "untrusted_evidence": ("tool owner", "Quarantine it and query the trusted source."),
 "mismatched_evidence": ("tool owner", "Quarantine it and check the adapter."),
 "stale_evidence": ("tool owner", "Fetch a fresh record."),
 "contradiction": ("human reviewer", "Reconcile the records before answering."),
 "tool_timeout": ("tool owner", "Retry later or escalate."),
 "tool_failed": ("tool owner", "Check the account source, then retry."),
}
