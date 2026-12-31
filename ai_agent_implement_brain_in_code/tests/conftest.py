import pytest
from implement_brain_in_code.contract import Request

@pytest.fixture
def make():
    def _make(**kw):
        base = dict(correlation_id="c1", request_id="r1", user_id="agent-7", role="support_agent",
                    goal="help customer", facts={"account_id": "ACC-1001"})
        return Request(**{**base, **kw})
    return _make
