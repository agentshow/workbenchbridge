import json
import re
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

from workbenchbridge.server import BridgeHTTPHandler, BridgeService

from helpers import TempProject, make_config

SESSION_ID_RE = re.compile(r"^[0-9a-f]{32}$")


class ServerSessionHeaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = TempProject()
        self.root = self.temp.__enter__()
        self.service = BridgeService.from_config(make_config(self.root))
        BridgeHTTPHandler.service = self.service
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), BridgeHTTPHandler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.service.close()
        self.temp.__exit__(None, None, None)

    def _request(self, headers=None):
        body = json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "1"},
                },
            }
        ).encode("utf-8")
        conn = HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request(
                "POST",
                "/mcp",
                body=body,
                headers={"Content-Type": "application/json", **(headers or {})},
            )
            response = conn.getresponse()
            payload = json.loads(response.read().decode("utf-8"))
            return response.status, response.getheader("Mcp-Session-Id"), payload
        finally:
            conn.close()

    def test_client_supplied_session_id_is_not_reflected(self):
        status, session_id, payload = self._request(
            {"Mcp-Session-Id": "client-controlled-value"}
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["result"]["serverInfo"]["name"], "workbenchbridge")
        self.assertIsNotNone(session_id)
        self.assertNotEqual(session_id, "client-controlled-value")
        self.assertRegex(session_id, SESSION_ID_RE)

    def test_server_issues_session_id_when_header_is_absent(self):
        status, session_id, _ = self._request()
        self.assertEqual(status, 200)
        self.assertIsNotNone(session_id)
        self.assertRegex(session_id, SESSION_ID_RE)

    def test_notification_response_uses_server_session_id(self):
        body = json.dumps(
            {"jsonrpc": "2.0", "method": "notifications/initialized"}
        ).encode("utf-8")
        conn = HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request(
                "POST",
                "/mcp",
                body=body,
                headers={"Content-Type": "application/json"},
            )
            response = conn.getresponse()
            session_id = response.getheader("Mcp-Session-Id")
            response.read()
        finally:
            conn.close()
        self.assertEqual(response.status, 204)
        self.assertIsNotNone(session_id)
        self.assertRegex(session_id, SESSION_ID_RE)
