"""Guardrails for the Business Research Agent."""
from dataclasses import dataclass, field
from typing import Callable, Any


class GuardrailError(RuntimeError): pass
class StepLimitExceeded(GuardrailError): pass
class ToolNotAllowed(GuardrailError): pass
class CostLimitExceeded(GuardrailError): pass


@dataclass
class Guardrails:
    max_steps: int = 20
    max_cost_usd: float = 0.25
    allowed_tools: set[str] = field(default_factory=lambda: {
        "web_search", "fetch_page", "local_model", "save_report"
    })
    input_cost_per_1k: float = 0.0
    output_cost_per_1k: float = 0.0
    steps_used: int = 0
    cost_used_usd: float = 0.0

    def step(self, label: str):
        if self.steps_used >= self.max_steps:
            raise StepLimitExceeded(
                f"Step limit reached ({self.steps_used}/{self.max_steps}); blocked: {label}"
            )
        self.steps_used += 1
        print(f"[GUARDRAIL] step {self.steps_used}/{self.max_steps}: {label}")

    def run_tool(self, name: str, fn: Callable[..., Any], *args, **kwargs):
        if name not in self.allowed_tools:
            raise ToolNotAllowed(f"Tool '{name}' is not allowlisted.")
        self.step(f"tool:{name}")
        return fn(*args, **kwargs)

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        return (input_tokens / 1000 * self.input_cost_per_1k
                + output_tokens / 1000 * self.output_cost_per_1k)

    def check_cost(self, projected: float):
        if self.cost_used_usd + projected > self.max_cost_usd:
            raise CostLimitExceeded(
                f"Cost cap exceeded: projected ${self.cost_used_usd + projected:.4f}, "
                f"cap ${self.max_cost_usd:.4f}"
            )

    def record_cost(self, amount: float):
        self.check_cost(amount)
        self.cost_used_usd += amount


def execute_protected_action(action: str, target: str, preview: str,
                             handler: Callable[..., Any], *args, **kwargs):
    """The only route for outbound post/send/publish actions."""
    if action not in {"post", "send", "publish"}:
        raise GuardrailError(f"Unsupported protected action: {action}")
    print("\nHUMAN APPROVAL REQUIRED")
    print(f"Action: {action.upper()}\nTarget: {target}\nPreview:\n{preview[:1500]}")
    answer = input("Type APPROVE to continue, anything else to cancel: ").strip()
    if answer != "APPROVE":
        print("[GUARDRAIL] Cancelled; no outbound action performed.")
        return None
    print("[GUARDRAIL] Approval received.")
    return handler(*args, **kwargs)
