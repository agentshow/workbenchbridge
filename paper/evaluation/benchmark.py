"""Reproducible microbenchmarks for the WorkbenchBridge technical report.

Run from the repository root:

    python paper/evaluation/benchmark.py

The benchmark uses the deterministic demo databases and a temporary audit log.
It reports in-process tool latency, localhost HTTP MCP latency, audit
verification cost, policy-decision cost, and context-snapshot size.
"""

from __future__ import annotations

import http.client
import json
import statistics
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "tests"))

from helpers import TempProject, make_config  # noqa: E402
from workbenchbridge.server import BridgeHTTPHandler, BridgeService  # noqa: E402
from workbenchbridge.snapshot import build_snapshot  # noqa: E402


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def describe(values: list[float]) -> dict:
    return {
        "n": len(values),
        "mean_ms": round(statistics.mean(values), 3),
        "p50_ms": round(percentile(values, 0.50), 3),
        "p95_ms": round(percentile(values, 0.95), 3),
        "p99_ms": round(percentile(values, 0.99), 3),
        "min_ms": round(min(values), 3),
        "max_ms": round(max(values), 3),
    }


def in_process_tool(service: BridgeService, tool: str, token: str, args: dict, n: int = 200) -> dict:
    user = service.policy.authenticate(token)
    for _ in range(20):
        service.registry.call(tool, args, user)
    timings: list[float] = []
    for _ in range(n):
        started = time.perf_counter()
        service.registry.call(tool, args, user)
        timings.append((time.perf_counter() - started) * 1000)
    return {"tool": tool, **describe(timings)}


def run_http(service: BridgeService, n: int = 200) -> dict:
    class QuietHandler(BridgeHTTPHandler):
        def log_message(self, fmt, *args):  # noqa: A003
            pass

    QuietHandler.service = service
    server = ThreadingHTTPServer(("127.0.0.1", 8899), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    request = json.dumps(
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
    ).encode("utf-8")

    def call() -> None:
        connection = http.client.HTTPConnection("127.0.0.1", 8899, timeout=10)
        connection.request(
            "POST",
            "/mcp",
            request,
            {
                "Content-Type": "application/json",
                "Authorization": "Bearer demo-finance-token",
            },
        )
        response = connection.getresponse()
        response.read()
        connection.close()

    for _ in range(20):
        call()
    timings: list[float] = []
    for _ in range(n):
        started = time.perf_counter()
        call()
        timings.append((time.perf_counter() - started) * 1000)

    server.shutdown()
    server.server_close()
    return {"transport": "HTTP localhost", **describe(timings)}


def main() -> None:
    with TempProject() as root:
        config = make_config(Path(root))
        service = BridgeService.from_config(config)

        results = {
            "environment": {
                "python": sys.version.split()[0],
                "platform": sys.platform,
                "note": "2 vCPU cloud VM; deterministic SQLite demo data; single process",
            },
            "tools": [
                in_process_tool(
                    service,
                    "query_metric",
                    "demo-finance-token",
                    {
                        "metric_name": "net_revenue",
                        "dimensions": ["region"],
                        "filters": {"period": "2026Q4"},
                        "limit": 50,
                    },
                ),
                in_process_tool(
                    service,
                    "describe_metric",
                    "demo-finance-token",
                    {"metric_name": "net_revenue"},
                ),
                in_process_tool(
                    service,
                    "get_entity_profile",
                    "demo-sales-token",
                    {"entity_type": "customer", "entity_id": "C001"},
                ),
                in_process_tool(
                    service,
                    "search_context",
                    "demo-sales-token",
                    {"query": "renewal", "limit": 5},
                ),
            ],
        }

        started = time.perf_counter()
        audit = service.audit.verify()
        audit_ms = (time.perf_counter() - started) * 1000
        snapshot = build_snapshot(
            config, service.manifest, service.policy, service.audit
        )

        user = service.policy.authenticate("demo-finance-token")
        metric = service.manifest.metric("net_revenue")
        started = time.perf_counter()
        for _ in range(10000):
            service.policy.can_access_metric(user, "net_revenue", metric)
        policy_us = (time.perf_counter() - started) * 1e6 / 10000

        results["audit"] = {
            "events_checked": audit.get("checked"),
            "valid": audit.get("valid"),
            "verify_ms": round(audit_ms, 3),
            "verify_ms_per_event": round(audit_ms / max(1, audit.get("checked", 1)), 3),
        }
        results["snapshot"] = {
            "pretty_json_bytes": len(
                json.dumps(snapshot, ensure_ascii=False, indent=2).encode("utf-8")
            )
        }
        results["policy"] = {"decision_us": round(policy_us, 3)}
        results["http"] = run_http(service)

        print(json.dumps(results, indent=2))
        service.close()


if __name__ == "__main__":
    main()
