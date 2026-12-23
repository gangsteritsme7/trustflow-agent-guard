import unittest
from trustflow import Guard, Rule, ToolCall, Origin, ToolRouter, DeniedToolCall
from trustflow_adapters import invoke_mapping, wrap_invoke, wrap_run

class RouterTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.guard = Guard({"read": Rule({"target"}, {"notes"}), "send": Rule({"target"}, {"owner"}, True)})
        self.seen = []
        self.router = ToolRouter(self.guard, {"read": self.read, "send": self.read})
    def read(self, target):
        self.seen.append(target)
        return "result"
    def test_valid_routed(self):
        self.assertEqual(self.router.execute(ToolCall("read", {"target":"notes"}, Origin.USER)), "result")
        self.assertEqual(self.seen, ["notes"])
    def test_denied_never_executes(self):
        for call in [ToolCall("read",{"target":"private"},Origin.USER), ToolCall("read",{"target":"notes"},Origin.EXTERNAL), ToolCall("send",{"target":"owner"},Origin.USER), ToolCall("read",{"target":"notes"},"user")]:
            with self.assertRaises(DeniedToolCall):
                self.router.execute(call)
        self.assertEqual(self.seen, [])
    def test_snapshot(self):
        args = {"target":"notes"}
        call = ToolCall("read",args,Origin.USER)
        args["target"] = "private"
        with self.assertRaises(TypeError):
            call.arguments["target"] = "private"
        self.router.execute(call)
        self.assertEqual(self.seen, ["notes"])
    def test_bad_rule(self):
        with self.assertRaises(ValueError):
            Rule({"text"},{"notes"})
    def test_unknown_tool_redaction(self):
        with self.assertRaises(DeniedToolCall):
            self.router.execute(ToolCall("private-string", {},Origin.EXTERNAL))
        self.assertNotIn("private-string",repr(self.guard.audit))
    def test_unregistered_tool(self):
        empty = ToolRouter(self.guard,{})
        with self.assertRaises(DeniedToolCall):
            empty.execute(ToolCall("read",{"target":"notes"},Origin.USER))
    def test_missing_mapping_arguments(self):
        with self.assertRaises(ValueError):
            invoke_mapping(self.router, {"name":"read"}, origin=Origin.USER)
    def test_model_origin_ignored(self):
        with self.assertRaises(DeniedToolCall):
            invoke_mapping(self.router, {"name":"read","args":{"target":"notes"},"origin":"user"}, origin=Origin.EXTERNAL)
        self.assertEqual(self.seen,[])
    def test_framework_protocol_adapters(self):
        class LC:
            def invoke(self, args):
                return args["target"]
        class Crew:
            def run(self, **args):
                return args["target"]
        for wrapper, tool in ((wrap_invoke, LC()), (wrap_run, Crew())):
            router = ToolRouter(self.guard, {"read": wrapper(tool)})
            self.assertEqual(invoke_mapping(router, {"name":"read","args":{"target":"notes"}}, origin=Origin.USER), "notes")
    async def test_async(self):
        async def callback(target):
            return target.upper()
        router = ToolRouter(self.guard, {"read":callback})
        self.assertEqual(await router.aexecute(ToolCall("read",{"target":"notes"},Origin.USER)), "NOTES")
