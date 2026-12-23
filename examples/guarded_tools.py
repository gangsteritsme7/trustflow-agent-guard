"""A local mock integration; no model or network required."""
from trustflow import Guard, Rule, ToolRouter, Origin, DeniedToolCall
from trustflow_adapters import invoke_mapping

policy = Guard({"read": Rule({"target"}, {"public-notes"})})
router = ToolRouter(policy, {"read": lambda target: f"Read {target}"})
request = {"name": "read", "args": {"target": "public-notes"}}

if __name__ == "__main__":
    for origin in (Origin.USER, Origin.EXTERNAL):
        try:
            print(origin.value, invoke_mapping(router, request, origin=origin))
        except DeniedToolCall as exc:
            print(origin.value, "denied:", exc)
