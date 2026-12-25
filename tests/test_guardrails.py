import pytest
from guardrails import Guardrails, StepLimitExceeded, ToolNotAllowed, CostLimitExceeded, execute_protected_action

def test_step_limit():
    g = Guardrails(max_steps=1)
    g.step("one")
    with pytest.raises(StepLimitExceeded):
        g.step("two")

def test_tool_allowlist():
    g = Guardrails()
    called = []
    with pytest.raises(ToolNotAllowed):
        g.run_tool("shell", lambda: called.append(1))
    assert called == []

def test_cost_cap():
    g = Guardrails(max_cost_usd=0.01)
    with pytest.raises(CostLimitExceeded):
        g.check_cost(0.02)

def test_approval_denied(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "NO")
    called = []
    assert execute_protected_action("publish", "demo", "preview",
                                    lambda: called.append(1)) is None
    assert called == []

def test_approval_granted(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "APPROVE")
    called = []
    execute_protected_action("send", "demo", "preview",
                             lambda: called.append(1))
    assert called == [1]
