import json
from pathlib import Path

DEFAULT = Path(__file__).parents[2] / "policies" / "default.json"

def load_policy(path: Path = DEFAULT) -> dict:
    return json.loads(path.read_text())

def may_use(policy: dict, role: str, action: str) -> bool:
    return action in policy["roles"].get(role, [])

def owns(policy: dict, user_id: str, account_id: str) -> bool:
    return account_id in policy["ownership"].get(user_id, [])
