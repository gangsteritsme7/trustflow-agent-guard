# TrustFlow Agent Guard

A dependency-free Python policy gate and execution router for tool-using AI agents, inspired by the TRUSTFLOW student project concept.

**Status:** v0.2.0 experimental prototype, MIT-licensed. It is not production-certified security middleware.

## Install and run

Python 3.10+; no API key needed. Install from this repository (not yet published to PyPI).

```sh
git clone https://github.com/gangsteritsme7/trustflow-agent-guard.git
cd trustflow-agent-guard
python -m pip install .
trustflow-demo
python -m unittest discover -s tests -v
python examples/guarded_tools.py
```

## Guarded execution

The host registers a policy and trusted tool implementations. A proposed call must match the allowed tool, fields, target and origin. Arguments are snapshotted before evaluation. Unknown tools, external origins and review-required actions are denied before execution.

```python
from trustflow import Guard, Rule, ToolRouter, ToolCall, Origin

guard = Guard({"read_note": Rule({"target"}, {"public-notes"})})
router = ToolRouter(guard, {"read_note": lambda target: f"Read {target}"})
result = router.execute(ToolCall("read_note", {"target": "public-notes"}, Origin.USER))
print(result)
```

The `aexecute` entry point accepts asynchronous callbacks, too.

## Framework integration

The optional protocol adapters in `trustflow_adapters` work with tool-call mappings and trusted objects that expose `invoke(input)` (LangChain-style) or `run(**kwargs)` (CrewAI-style).
They are exercised with mocks, not integration-tested against installed framework versions, and do not automatically intercept framework execution. The host must route every proposed action through the guard.

```python
from trustflow_adapters import invoke_mapping, wrap_invoke

# Register a trusted tool object in host code:
# router = ToolRouter(guard, {"read_note": wrap_invoke(my_langchain_tool)})
result = invoke_mapping(router, {"name": "read_note", "args": {"target": "public-notes"}},
                        origin=Origin.USER)
```

## Evaluation and limitations

The CLI demo simulates ten policy decisions (five allowed, five denied). Unit tests cover invalid provenance, argument snapshots, target restrictions, blocked side effects, async callbacks and mock adapters. These are controlled tests, not evidence of real-world protection or external adoption.

The host must derive provenance from trusted runtime metadata, not LLM-generated fields. The guard is not a sandbox and cannot prevent a malicious registered tool, resource exhaustion, dependencies that change during execution, or misuse of trusted identities. Human-review rules deny by default; no approval workflow is implemented.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Contributions should solve real problems, be openly reviewed and include tests where feasible.
