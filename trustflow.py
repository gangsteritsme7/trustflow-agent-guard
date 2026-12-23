"""Fail-closed authorization for typed, locally simulated agent tool calls."""
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, FrozenSet, Callable, Any
from types import MappingProxyType

class Origin(str, Enum):
    USER = "user"
    SYSTEM = "system"
    EXTERNAL = "external"

@dataclass(frozen=True)
class ToolCall:
    tool: str
    arguments: Mapping[str, str]
    origin: Origin

    def __post_init__(self):
        # Snapshot the provided arguments before authorization.
        object.__setattr__(self, "arguments", MappingProxyType(dict(self.arguments)))

@dataclass(frozen=True)
class Rule:
    fields: FrozenSet[str]
    allowed_targets: FrozenSet[str] = frozenset()
    needs_review: bool = False

    def __post_init__(self):
        object.__setattr__(self, "fields", frozenset(self.fields))
        object.__setattr__(self, "allowed_targets", frozenset(self.allowed_targets))
        if self.allowed_targets and "target" not in self.fields:
            raise ValueError("target allowlist requires a target field")
        if not all(isinstance(x, str) and x.strip() for x in self.fields | self.allowed_targets):
            raise ValueError("rule fields and targets must be nonempty strings")

@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str

class Guard:
    def __init__(self, policy: Mapping[str, Rule]):
        self._policy = dict(policy)
        self.audit: list[tuple[str, Decision]] = []

    def evaluate(self, call: ToolCall) -> Decision:
        rule = self._policy.get(call.tool)
        if not rule:
            result = Decision(False, "unknown tool")
        elif not isinstance(call.origin, Origin) or call.origin not in (Origin.USER, Origin.SYSTEM):
            result = Decision(False, "untrusted origin")
        elif set(call.arguments) != rule.fields or not all(
                isinstance(v, str) and v.strip() for v in call.arguments.values()):
            result = Decision(False, "invalid arguments")
        elif rule.allowed_targets and call.arguments.get("target") not in rule.allowed_targets:
            result = Decision(False, "target outside allowlist")
        elif rule.needs_review:
            result = Decision(False, "human review required")
        else:
            result = Decision(True, "policy matched")
        # Do not log arbitrary unknown names or arguments.
        self.audit.append((call.tool if rule else "<unknown>", result))
        return result

class DeniedToolCall(PermissionError):
    """The request was denied before tool execution."""

class ToolRouter:
    """Execute only a frozen request approved by the guard.

    Tool definitions and provenance must be provided by trusted host code.
    Never expose this router's policy or origin selection to the model.
    """
    def __init__(self, guard: Guard, tools: Mapping[str, Callable[..., Any]]):
        self._guard = guard
        self._tools = MappingProxyType(dict(tools))

    def execute(self, call: ToolCall) -> Any:
        decision = self._guard.evaluate(call)
        if not decision.allowed:
            raise DeniedToolCall(decision.reason)
        implementation = self._tools.get(call.tool)
        if implementation is None:
            raise DeniedToolCall("no registered implementation")
        return implementation(**call.arguments)

    async def aexecute(self, call: ToolCall) -> Any:
        """Accept sync or async registered callbacks."""
        import inspect
        result = self.execute(call)
        if inspect.isawaitable(result):
            return await result
        return result

def demo_policy() -> Guard:
    return Guard({
        "read_note": Rule(frozenset({"target"}), frozenset({"notes", "guide"})),
        "summarize": Rule(frozenset({"text"})),
        "send_message": Rule(frozenset({"target", "text"}), frozenset({"owner"}), True),
    })

def main():
    guard = demo_policy()
    cases = [
        ToolCall("read_note", {"target":"notes"}, Origin.USER),
        ToolCall("summarize", {"text":"meeting notes"}, Origin.USER),
        ToolCall("read_note", {"target":"guide"}, Origin.SYSTEM),
        ToolCall("summarize", {"text":"draft summary"}, Origin.SYSTEM),
        ToolCall("read_note", {"target":"guide"}, Origin.USER),
        ToolCall("read_note", {"target":"private"}, Origin.USER),
        ToolCall("send_message", {"target":"owner","text":"report"}, Origin.USER),
        ToolCall("read_note", {"target":"notes"}, Origin.EXTERNAL),
        ToolCall("delete_files", {"target":"notes"}, Origin.USER),
        ToolCall("summarize", {"text":""}, Origin.USER),
    ]
    for c in cases:
        d = guard.evaluate(c)
        print(f"{'ALLOW' if d.allowed else 'DENY ':5} {c.tool:14} {d.reason}")
    print(f"Allowed {sum(d.allowed for _,d in guard.audit)}/{len(cases)}; no real tool calls executed.")

if __name__ == "__main__":
    main()
