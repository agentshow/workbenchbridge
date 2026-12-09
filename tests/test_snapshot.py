import json
import unittest

from workbenchbridge.config import AppConfig
from workbenchbridge.server import BridgeService
from workbenchbridge.snapshot import SNAPSHOT_VERSION, build_snapshot

from helpers import TempProject, make_config


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = TempProject()
        self.root = self.temp.__enter__()
        self.config: AppConfig = make_config(self.root)
        self.service = BridgeService.from_config(self.config)

    def tearDown(self):
        self.service.close()
        self.temp.__exit__(None, None, None)

    def test_snapshot_contains_manifest_policy_and_sources(self):
        snapshot = build_snapshot(
            self.config, self.service.manifest, self.service.policy, self.service.audit
        )
        self.assertEqual(snapshot["snapshot_version"], SNAPSHOT_VERSION)
        self.assertIn("net_revenue", snapshot["manifest"]["metrics"])
        self.assertIn("customer", snapshot["manifest"]["entities"])
        self.assertIn("sales", snapshot["policy"]["roles"])
        self.assertEqual(
            {source["name"] for source in snapshot["sources"]},
            {"crm", "erp", "finance", "knowledge"},
        )
        self.assertTrue(snapshot["audit"]["valid"])

    def test_snapshot_does_not_leak_rows_tokens_or_paths(self):
        snapshot = build_snapshot(
            self.config, self.service.manifest, self.service.policy, self.service.audit
        )
        rendered = json.dumps(snapshot, ensure_ascii=False)
        self.assertNotIn("Alpha Manufacturing", rendered)
        self.assertNotIn("demo-sales-token", rendered)
        self.assertNotIn(str(self.root), rendered)
        self.assertNotIn("SELECT", rendered.upper())


if __name__ == "__main__":
    unittest.main()
