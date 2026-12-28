"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import AppConfig
from .demo import seed
from .manifest import validate_manifest_data
from .server import BridgeService, run_server
from .snapshot import build_snapshot
from .stdio import run_stdio
from .tools import ToolError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workbenchbridge",
        description="Vendor-neutral interoperability control plane for enterprise AI systems.",
    )
    parser.add_argument(
        "--config",
        default="config/config.json",
        help="Path to config JSON (default: config/config.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("serve", help="Run the HTTP MCP server")
    sub.add_parser("version", help="Print the version")

    stdio_parser = sub.add_parser("stdio", help="Run the stdio MCP transport")
    stdio_parser.add_argument("--token", default=None, help="User token for this host")

    seed_parser = sub.add_parser("seed-demo", help="Create deterministic demo databases")
    seed_parser.add_argument("--root", default=None, help="Project root (default: auto)")

    sub.add_parser("verify-audit", help="Verify the audit hash chain")

    validate_parser = sub.add_parser(
        "validate-manifest",
        help="Validate a semantic manifest without starting the server",
    )
    validate_parser.add_argument(
        "--path",
        default="config/manifest.json",
        help="Path to manifest JSON (default: config/manifest.json)",
    )

    snapshot_parser = sub.add_parser(
        "snapshot",
        help="Export a non-data-bearing context snapshot (semantic contract, policy roles, sources, audit anchor)",
    )
    snapshot_parser.add_argument(
        "--output",
        default=None,
        help="Write JSON to this path (default: print to stdout)",
    )

    call_parser = sub.add_parser("call", help="Call one MCP tool locally")
    call_parser.add_argument("--tool", required=True)
    call_parser.add_argument("--user", required=True, help="User bearer token")
    call_parser.add_argument("--args", default="{}", help="JSON object of tool arguments")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        print(__version__)
        return 0

    if args.command == "seed-demo":
        root = Path(args.root).expanduser().resolve() if args.root else None
        print(json.dumps(seed(root), ensure_ascii=False, indent=2))
        return 0

    if args.command == "validate-manifest":
        manifest_path = Path(args.path).expanduser().resolve()
        try:
            raw = manifest_path.read_text(encoding="utf-8")
        except OSError as exc:
            print(
                json.dumps(
                    {
                        "status": "error",
                        "path": str(manifest_path),
                        "errors": [f"Unable to read manifest: {exc}"],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 2
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(
                json.dumps(
                    {
                        "status": "error",
                        "path": str(manifest_path),
                        "errors": [f"Invalid JSON: {exc}"],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 2

        errors, warnings = validate_manifest_data(data)
        metrics = data.get("metrics") if isinstance(data, dict) else None
        entities = data.get("entities") if isinstance(data, dict) else None
        result = {
            "status": "invalid" if errors else "ok",
            "path": str(manifest_path),
            "metrics": len(metrics) if isinstance(metrics, dict) else 0,
            "entities": len(entities) if isinstance(entities, dict) else 0,
            "errors": errors,
            "warnings": warnings,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if errors else 0

    config = AppConfig.load(args.config)

    if args.command == "serve":
        run_server(config)
        return 0

    if args.command == "stdio":
        run_stdio(config, args.token)
        return 0

    if args.command == "verify-audit":
        service = BridgeService.from_config(config)
        try:
            print(json.dumps(service.audit.verify(), ensure_ascii=False, indent=2))
        finally:
            service.close()
        return 0

    if args.command == "snapshot":
        service = BridgeService.from_config(config)
        try:
            payload = build_snapshot(
                config, service.manifest, service.policy, service.audit
            )
        finally:
            service.close()
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.output:
            target = Path(args.output).expanduser()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
        return 0

    if args.command == "call":
        try:
            arguments = json.loads(args.args)
        except json.JSONDecodeError as exc:
            print(f"Invalid --args JSON: {exc}", file=sys.stderr)
            return 2
        service = BridgeService.from_config(config)
        try:
            user = service.policy.authenticate(args.user)
            result = service.registry.call(args.tool, arguments, user)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        except ToolError as exc:
            print(
                json.dumps(
                    {"error": exc.message, "code": exc.code, **exc.data},
                    ensure_ascii=False,
                    indent=2,
                ),
                file=sys.stderr,
            )
            return 1
        finally:
            service.close()

    parser.print_help()
    return 2
