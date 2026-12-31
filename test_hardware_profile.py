import json, unittest
from unittest.mock import patch
from hardware_profile import snapshot, private_context
from ariadne import LocalModel
from move_lab import design_call
class Response:
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def read(self): return b'{"message":{"content":"{}"}}'
class FakeOpener:
    def __init__(self): self.payloads=[]
    def open(self,req,timeout=None):
        self.payloads.append(json.loads(req.data))
        return Response()
class HardwareTests(unittest.TestCase):
    def test_profile_and_resources(self):
        d=snapshot()
        self.assertIn("available_ram_gib_now",d)
        self.assertIn("workspace_free_gib_now",d)
        self.assertIn("Private workstation",private_context())
        self.assertNotIn("hostname",d)
    def test_both_model_paths(self):
        c=LocalModel()
        c.opener=FakeOpener()
        with patch.object(c,"tags",return_value=["qwen3.5:4b"]):
            c.chat("qwen3.5:4b","research")
            c.chat("qwen3.5:4b","review",True)
            design_call(c,"qwen3.5:4b",{"task":"test"})
        self.assertEqual(len(c.opener.payloads),3)
        for payload in c.opener.payloads:
            content=payload["messages"][0]["content"]
            self.assertIn("Private workstation",content)
            self.assertIn("available_ram_gib_now",content)
            self.assertIn("never publish",content)
            self.assertEqual(payload["options"]["num_ctx"],8192)
            self.assertEqual(payload["model"],"qwen3.5:4b")
    def test_missing_profile_is_not_fatal(self):
        import pathlib
        with patch("hardware_profile.PROFILE",pathlib.Path("absent-test-hardware-profile.json")):
            d=snapshot()
            self.assertNotIn("cpu",d)
            self.assertIn("available_ram_gib_now",d)
