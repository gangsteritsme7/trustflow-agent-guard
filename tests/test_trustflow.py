import unittest
from trustflow import demo_policy, ToolCall, Origin

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.guard = demo_policy()
    def evaluate(self, tool, args, origin=Origin.USER):
        return self.guard.evaluate(ToolCall(tool,args,origin))
    def test_allowed(self):
        self.assertTrue(self.evaluate("read_note", {"target":"notes"}).allowed)
    def test_unknown_tool(self):
        self.assertFalse(self.evaluate("unknown", {}).allowed)
    def test_external_origin(self):
        self.assertFalse(self.evaluate("summarize", {"text":"hello"}, Origin.EXTERNAL).allowed)
    def test_unapproved_target(self):
        self.assertFalse(self.evaluate("read_note", {"target":"private"}).allowed)
    def test_human_review(self):
        self.assertFalse(self.evaluate("send_message", {"target":"owner","text":"hello"}).allowed)
    def test_argument_schema(self):
        for args in ({}, {"text":" "}, {"text":"x","extra":"y"}, {"text":1}):
            self.assertFalse(self.evaluate("summarize", args).allowed)
    def test_audit_redaction(self):
        self.evaluate("summarize", {"text":"private value"})
        self.assertNotIn("private value", repr(self.guard.audit))
    def test_system_allowed(self):
        self.assertTrue(self.evaluate("read_note", {"target":"guide"}, Origin.SYSTEM).allowed)

if __name__ == "__main__":
    unittest.main()
