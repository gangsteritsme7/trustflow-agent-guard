# TrustFlow Agent Guard

A small dependency-free Python policy gate for tool-using AI agents, inspired by the TRUSTFLOW student project concept. It evaluates proposed calls before execution using provenance, an explicit tool schema, target allowlists and human-review requirements. Unknown or invalid requests are denied by default.

## Try locally
Python 3.10+; no API key or paid model required.

```sh
python trustflow.py
python -m unittest discover -s tests -v
```

The demo presents ten simulated calls: five permitted and five blocked. It does not execute tools or access external systems.

## Integrate
```python
from trustflow import demo_policy, ToolCall, Origin
guard = demo_policy()
decision = guard.evaluate(ToolCall("read_note", {"target":"notes"}, Origin.USER))
if decision.allowed:
    print("Application may execute the pre-registered tool.")
```

The host must establish provenance from trusted runtime metadata, not LLM-generated text; normalize and validate arguments, then execute exactly the authorized request. The prototype never approves a review-required operation. Production systems need authenticated approval, immutable requests, durable logs, separate execution isolation, and protection against confused-deputy/TOCTOU risks.

## Contributing
Reproduce a failing case with a test, document the security assumption, then open a small PR. No real credentials or production data in examples. Current status: initial prototype, not production-certified security middleware.
