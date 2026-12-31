"""Intentionally failing fixture: the assignment's reference pattern accepts an empty account ID."""
def reference_think(facts):
    return "ask_for_account_id" if "account_id" not in facts else "lookup_account"

got = reference_think({"account_id": ""})
assert got == "ask_for_account_id", f"DEFECT: empty account_id produced {got!r}"
