"""Optional protocol adapters that do not import third-party frameworks."""
from typing import Any
from trustflow import ToolRouter, ToolCall, Origin


def invoke_mapping(router: ToolRouter, payload: dict[str, Any], *, origin: Origin) -> Any:
    """Route a LangChain-style tool-call mapping with name and args.

    The host supplies origin independently, not from the model payload.
    This adapter does not automatically intercept framework tool execution.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("name"), str):
        raise ValueError("tool call requires a string name")
    if not isinstance(payload.get("args"), dict):
        raise ValueError("tool call requires an args mapping")
    return router.execute(ToolCall(payload["name"], payload["args"], origin))


def wrap_invoke(tool: Any):
    """Adapt a trusted LangChain-style object's invoke(input) method."""
    def call(**kwargs):
        return tool.invoke(kwargs)
    return call


def wrap_run(tool: Any):
    """Adapt a trusted CrewAI-style object's run(**kwargs) method."""
    def call(**kwargs):
        return tool.run(**kwargs)
    return call
