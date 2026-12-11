import json
import os
import shutil
import subprocess
import sys
import time
import unittest
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run(*args, **kwargs):
    return subprocess.run(
        args,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        **kwargs,
    )


class DockerComposeSmokeTest(unittest.TestCase):
    """Exercise the documented Compose path on the Linux CI runner.

    This is intentionally skipped outside CI so a normal local unit-test run
    does not require Docker. The job runs once, on Python 3.12, to avoid paying
    the image build cost three times in the test matrix.
    """

    @classmethod
    def setUpClass(cls):
        if os.environ.get("CI") != "true":
            raise unittest.SkipTest("Compose smoke test runs only in CI")
        if sys.version_info[:2] != (3, 12):
            raise unittest.SkipTest("Compose smoke test runs once, on Python 3.12")
        if shutil.which("docker") is None:
            raise unittest.SkipTest("docker is not installed")

        cls.compose = ["docker", "compose", "-p", "wb-smoke"]
        up = _run(*cls.compose, "up", "--build", "-d", timeout=900)
        if up.returncode != 0:
            logs = _run(*cls.compose, "logs", "--no-color", timeout=120)
            raise AssertionError(f"docker compose up failed\n{up.stdout}\n{logs.stdout}")

        deadline = time.time() + 90
        last_error = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen("http://127.0.0.1:8787/health", timeout=3) as response:
                    cls.health = json.loads(response.read().decode())
                break
            except Exception as exc:  # noqa: BLE001 - surface the last probe error
                last_error = exc
                time.sleep(2)
        else:
            logs = _run(*cls.compose, "logs", "--no-color", timeout=120)
            raise AssertionError(f"health endpoint did not become ready: {last_error}\n{logs.stdout}")

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "compose"):
            _run(*cls.compose, "down", "-v", timeout=120)

    def test_health_and_demo_queries(self):
        self.assertEqual(self.health["status"], "ok")
        self.assertEqual(self.health["sources"], ["crm", "erp", "finance", "knowledge"])
        self.assertEqual(self.health["tools"], 4)

        request = urllib.request.Request(
            "http://127.0.0.1:8787/mcp",
            data=json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "query_metric",
                        "arguments": {
                            "metric_name": "net_revenue",
                            "filters": {"period": "2026Q4"},
                        },
                    },
                }
            ).encode(),
            headers={
                "Authorization": "Bearer demo-finance-token",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode())
        result = payload["result"]["structuredContent"]
        self.assertEqual(result["row_count"], 3)
        self.assertEqual(result["unit"], "CNY")
        rows = {row["region"]: row["net_revenue"] for row in result["rows"]}
        self.assertEqual(rows, {"east": 315000.0, "south": 128000.0, "north": 190000.0})

        audit_request = urllib.request.Request(
            "http://127.0.0.1:8787/admin/audit/verify",
            headers={"X-Admin-Token": "demo-admin-token"},
        )
        with urllib.request.urlopen(audit_request, timeout=10) as response:
            audit = json.loads(response.read().decode())
        self.assertIs(audit["valid"], True)


if __name__ == "__main__":
    unittest.main()
