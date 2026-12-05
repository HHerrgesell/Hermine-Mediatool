"""message/content must be fetched with preview=true (do not reset the user's unread counter).

Run: python3 -m unittest tests.test_preview_read -v
"""
import asyncio
import unittest
from unittest import mock

from src.api.hermine_client import HermineClient


class PreviewReadTest(unittest.TestCase):
    def _client(self):
        c = HermineClient.__new__(HermineClient)   # no network / no session setup
        c.file_domain = "https://files.example"
        return c

    def test_media_fetch_uses_preview(self):
        c = self._client()
        calls = []

        def fake_post(ep, data, *a, **k):
            calls.append((ep, dict(data)))
            return {"messages": []}

        c._post = fake_post
        with mock.patch.object(HermineClient, "MARK_READ", False):
            asyncio.run(c.get_media_files("259009"))
        self.assertEqual(calls[0][0], "message/content")
        self.assertEqual(calls[0][1].get("preview"), "true")

    def test_opt_out_restores_old_behaviour(self):
        c = self._client()
        with mock.patch.object(HermineClient, "MARK_READ", True):
            self.assertNotIn("preview", c._content_params({"channel_id": "1"}))

    def test_params_not_mutated(self):
        c = self._client()
        p = {"channel_id": "1"}
        with mock.patch.object(HermineClient, "MARK_READ", False):
            self.assertEqual(c._content_params(p)["preview"], "true")
        self.assertNotIn("preview", p)


if __name__ == "__main__":
    unittest.main()
