---
title: "Quick start"
parent: "English"
nav_order: 1
---

# Quick start

Requirements: Python 3.11+.

## Run the demo

```bash
# from the repository root
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
python -m workbenchbridge seed-demo
python -m workbenchbridge --config config/config.json serve
```

The server starts at `http://127.0.0.1:8787`. Health check:

```bash
curl http://127.0.0.1:8787/health
```

Call a tool from the command line:

```bash
python -m workbenchbridge --config config/config.json call \
  --tool query_metric \
  --user demo-finance-token \
  --args '{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}'
```

Expected result: `east=315000`, `south=128000`, `north=190000`, unit `CNY`, with definition, sources and confidence.

## Docker Compose demo

Requirements: Docker Engine with Compose v2. From a fresh clone, no host-side seed step is needed: the image builds the deterministic demo databases during `docker compose build`.

```bash
# terminal 1 — from the repository root
docker compose up --build
```

Wait for the server line:

```text
WorkbenchBridge 0.1.3 listening on http://0.0.0.0:8787/mcp
```

In a second terminal, verify health, one permitted query, and the audit chain:

```bash
# health: four sources
curl -sS http://127.0.0.1:8787/health

# one permitted finance query
curl -sS -X POST http://127.0.0.1:8787/mcp \
  -H 'Authorization: Bearer demo-finance-token' \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"query_metric","arguments":{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}}}' \
  | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["result"]["structuredContent"], ensure_ascii=False, indent=2))'

# audit chain
curl -sS -H 'X-Admin-Token: demo-admin-token' \
  http://127.0.0.1:8787/admin/audit/verify
```

Health response:

```json
{"status": "ok", "name": "workbenchbridge", "version": "0.1.3", "tools": 4, "sources": ["crm", "erp", "finance", "knowledge"]}
```

Query response, reduced to the structured result:

```json
{
  "metric": "net_revenue",
  "name": "净收入",
  "period": "2026Q4",
  "dimensions": ["region"],
  "rows": [
    {"region": "east", "net_revenue": 315000.0, "orders": 4},
    {"region": "north", "net_revenue": 190000.0, "orders": 1},
    {"region": "south", "net_revenue": 128000.0, "orders": 2}
  ],
  "row_count": 3,
  "unit": "CNY",
  "sources": ["crm.customers", "erp.orders", "finance.payments"],
  "confidence": "high"
}
```

Audit response on a fresh `runtime/` after one query:

```json
{"valid": true, "checked": 1, "last_hash": "<sha256>"}
```

`checked` grows with later calls; `valid` must stay `true`.

The Compose file mounts `config/` read-only and `runtime/` read-write. `runtime/audit.db` persists across container restarts. Remove `runtime/audit.db` to start a new audit chain. This is a local demo, not a production deployment.

To stop:

```bash
docker compose down
```


### Quickstart smoke test

Both scripts check the version, seed demo data, start the server, check `/health`, run the permitted finance and denied intern queries, and verify the audit chain. They exit nonzero on failure and stop the server they started.

Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File scripts\quickstart-smoke.ps1
```

macOS/Linux (optional port argument, default `8787`)

```bash
bash scripts/quickstart-smoke.sh
```

## Demo identities

| Token | Role | What it can see |
| --- | --- | --- |
| `demo-sales-token` | Sales | East region only; PII masked; internal docs only |
| `demo-finance-token` | Finance | All regions; unmasked; confidential docs |
| `demo-intern-token` | Intern | East region only; no `net_revenue`; no customer profiles |

These tokens are fixtures. Never use them in production.

## Connect an MCP host

Any host that supports MCP over HTTP can connect to:

```text
URL:   http://127.0.0.1:8787/mcp
Auth:  Authorization: Bearer <user-token>
Name:  workbenchbridge
```

For a desktop host that launches MCP servers over stdio:

```json
{
  "mcpServers": {
    "workbenchbridge": {
      "command": "python",
      "args": ["-m", "workbenchbridge", "--config", "config/config.json", "stdio"],
      "env": {
        "WORKBENCHBRIDGE_TOKEN": "demo-finance-token",
        "PYTHONPATH": "src"
      }
    }
  }
}
```

A workbench connection is not a trust boundary: the bridge still authenticates the user and enforces policy on every call.

## Something went wrong?

See [Troubleshooting](troubleshooting.md) for missing modules, busy ports, missing demo databases, Windows execution policy, `Unauthorized` vs `Policy denied`, a silent stdio server, and a broken audit chain.

## Before real data

Read the [production checklist](../04-deployment/production-checklist.md). The SQLite connector is a demo; production needs read-only credentials, pooling, timeouts, rate limits and query pushdown.
