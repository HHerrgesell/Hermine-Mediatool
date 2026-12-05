"""Session/device persistence tests (no network).

Run: python3 -m unittest tests.test_session_persistence -v
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.api.hermine_client import HermineClient


class FakeResponse:
    def __init__(self, payload, ok=True, status_code=200):
        self._payload = payload
        self._ok = ok
        self.status_code = status_code

    def raise_for_status(self):
        pass

    def json(self):
        if self._ok:
            return {"status": {"value": "OK"}, "payload": self._payload}
        return {"status": {"value": "ERROR", "message": "invalid client_key"}, "payload": {}}


class FakeServer:
    """Minimal stand-in for the Stashcat API."""

    def __init__(self, valid_keys=("KEY-OLD",)):
        self.valid_keys = set(valid_keys)
        self.logins = []  # device_ids used for auth/login
        self.counter = 0

    def post(self, url, data=None, **kw):
        ep = url.split("/", 3)[-1]
        if ep == "auth/login":
            self.counter += 1
            key = f"KEY-NEW-{self.counter}"
            self.valid_keys.add(key)
            self.logins.append(data["device_id"])
            return FakeResponse({"client_key": key, "userinfo": {"id": "1", "socket_id": "s"}})
        if data.get("client_key") not in self.valid_keys:
            return FakeResponse({}, ok=False)
        if ep == "company/member":
            return FakeResponse({"companies": [{"id": "c1"}]})
        return FakeResponse({"ok": True})


class SessionPersistenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.file = Path(self.tmp.name) / "session.json"
        self.patch_file = mock.patch.object(HermineClient, "SESSION_CACHE_FILE", self.file)
        self.patch_file.start()
        os.environ.pop("HERMINE_DEVICE_ID", None)

    def tearDown(self):
        self.patch_file.stop()
        self.tmp.cleanup()
        os.environ.pop("HERMINE_DEVICE_ID", None)

    def make(self, server, **kw):
        with mock.patch("requests.Session.post", side_effect=server.post):
            client = HermineClient("https://api.example", "user@example", "pw", **kw)
        client.session.post = server.post
        return client

    def write_v1(self, client_key="KEY-OLD", expires="2000-01-01T00:00:00"):
        self.file.write_text(json.dumps({
            "device_id": "DEV-ORIGINAL", "client_key": client_key, "user_id": "1",
            "hidden_id": "s", "username": "user@example", "expires_at": expires}))

    def test_expired_v1_file_keeps_device_and_key(self):
        self.write_v1()
        server = FakeServer()
        c = self.make(server)
        self.assertEqual(c.device_id, "DEV-ORIGINAL")
        self.assertEqual(server.logins, [])  # still valid key -> no login at all

    def test_invalid_key_relogins_with_same_device(self):
        self.write_v1(client_key="KEY-DEAD")
        server = FakeServer()
        c = self.make(server)
        self.assertEqual(server.logins, ["DEV-ORIGINAL"])
        saved = json.loads(self.file.read_text())
        self.assertEqual(saved["device_id"], "DEV-ORIGINAL")
        self.assertEqual(saved["client_key"], c.client_key)
        self.assertEqual(saved["version"], 2)
        self.assertNotIn("expires_at", saved)
        self.assertEqual(oct(self.file.stat().st_mode & 0o777), "0o600")

    def test_new_install_generates_once_and_persists(self):
        server = FakeServer()
        c1 = self.make(server)
        c2 = self.make(server)
        self.assertEqual(c1.device_id, c2.device_id)
        self.assertEqual(len(server.logins), 1)

    def test_pinned_device_id_wins(self):
        self.write_v1()
        os.environ["HERMINE_DEVICE_ID"] = "DEV-PINNED"
        server = FakeServer()
        c = self.make(server)
        self.assertEqual(c.device_id, "DEV-PINNED")
        self.assertEqual(server.logins, ["DEV-PINNED"])  # foreign key discarded

    def test_midrun_expiry_relogins_once_then_stops(self):
        self.write_v1()
        server = FakeServer()
        c = self.make(server)
        server.valid_keys.clear()  # server kills the session mid-run
        self.assertEqual(c._post("channels/subscripted", {"company": "c1"}), {"ok": True})
        self.assertEqual(server.logins, ["DEV-ORIGINAL"])
        server.valid_keys.clear()  # dies again -> no second login in this run
        with self.assertRaises(ValueError):
            c._post("channels/subscripted", {"company": "c1"})
        self.assertEqual(len(server.logins), 1)

    def test_adopts_newer_key_from_shared_file_instead_of_login(self):
        self.write_v1(client_key="KEY-DEAD")
        server = FakeServer(valid_keys=("KEY-OTHER-TOOL",))
        # another tool on the same device logged in meanwhile and wrote the shared file
        data = json.loads(self.file.read_text())
        orig_load = HermineClient._load_session_cache

        def load_then_other_tool_writes(client):
            cache = orig_load(client)
            data["client_key"] = "KEY-OTHER-TOOL"
            self.file.write_text(json.dumps(data))
            return cache
        with mock.patch.object(HermineClient, "_load_session_cache", load_then_other_tool_writes):
            c = self.make(server)
        self.assertEqual(server.logins, [])
        self.assertEqual(c.client_key, "KEY-OTHER-TOOL")

    def test_save_keeps_foreign_fields(self):
        self.file.write_text(json.dumps({"device_id": "DEV-ORIGINAL", "client_key": "KEY-DEAD",
                                         "username": "user@example", "assist_field": 1}))
        self.make(FakeServer())
        saved = json.loads(self.file.read_text())
        self.assertEqual(saved["assist_field"], 1)
        self.assertEqual(saved["socket_id"], saved["hidden_id"])

    def test_post_does_not_mutate_caller_dict(self):
        self.write_v1()
        server = FakeServer()
        c = self.make(server)
        data = {"x": 1}
        c._post("some/endpoint", data)
        self.assertEqual(data, {"x": 1})


if __name__ == "__main__":
    unittest.main()
