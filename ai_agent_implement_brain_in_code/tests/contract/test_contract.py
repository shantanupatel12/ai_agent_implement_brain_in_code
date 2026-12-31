import ast, inspect, pytest
from implement_brain_in_code import core
from implement_brain_in_code.contract import Status
from implement_brain_in_code.state import SessionState

@pytest.mark.parametrize("field", ["goal", "correlation_id", "request_id", "user_id", "role"])
def test_required_fields(make, field):
    with pytest.raises(ValueError):
        make(**{field: " "})

def test_brain_imports_no_execution_modules():
    names = {n.module for n in ast.walk(ast.parse(inspect.getsource(core))) if isinstance(n, ast.ImportFrom)}
    assert names == {"contract", "evidence", "policy", "state"}

def test_cannot_complete_without_proposal():
    with pytest.raises(RuntimeError):
        SessionState().move(Status.COMPLETED)
