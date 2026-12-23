#!/usr/bin/env bash
# Run with bash scripts/quickstart-smoke.sh [port].
set -eu

step=setup
cleanup() {
    status=$?
    if [[ -n ${server_pid:-} ]]; then
        kill "$server_pid" 2>/dev/null || true
        wait "$server_pid" 2>/dev/null || true
    fi
    if [[ -n ${config:-} ]]; then rm -f "$config"; fi
    if [[ -n ${demo:-} ]]; then rm -rf "$demo"; fi
    if (( status != 0 )); then echo "FAIL: $step" >&2; fi
}
server_pid=
config=
demo=
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONPATH="$PWD/src" PYTHONIOENCODING=utf-8 WORKBENCHBRIDGE_HOST=127.0.0.1
port=${1-8787}
demo=$(mktemp -d "${TMPDIR:-/tmp}/quickstart.XXXXXX")
# Keep relative manifest, policy and user paths valid, but isolate demo writes.
config=$(mktemp config/quickstart.XXXXXX)
bridge=(python3 -m workbenchbridge --config "$config")

step="port $port"
python3 - "$port" "$config" "$demo" <<'PY'
import errno
import json
from pathlib import Path
import socket
import sys

port = int(sys.argv[1])
if not 1 <= port <= 65535:
    sys.exit("Expected a port between 1 and 65535")
with socket.socket() as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("127.0.0.1", port))
    except OSError as exc:
        if exc.errno == errno.EADDRINUSE:
            sys.exit(f"Port {port} is already in use")
        raise

config = json.loads(Path("config/config.json").read_text(encoding="utf-8"))
root = Path(sys.argv[3]).resolve()
config["server"]["port"] = port
config["audit_db"] = str(root / "audit.db")
for connector in config["connectors"]:
    connector["path"] = str(root / "examples/demo/data" / Path(connector["path"]).name)
Path(sys.argv[2]).write_text(json.dumps(config), encoding="utf-8")
PY

step=version
"${bridge[@]}" version
step=seed-demo
"${bridge[@]}" seed-demo --root "$demo"

step="serve / GET /health"
command "${bridge[@]}" serve &
server_pid=$!
python3 - "$port" "$server_pid" <<'PY'
import http.client
import json
import os
import sys
import time

deadline = time.monotonic() + 20
while time.monotonic() < deadline:
    os.kill(int(sys.argv[2]), 0)
    conn = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]), timeout=2)
    try:
        conn.request("GET", "/health")
        response = conn.getresponse()
        if response.status == 200 and json.load(response)["status"] == "ok":
            break
    except OSError:
        pass
    finally:
        conn.close()
    time.sleep(0.2)
else:
    sys.exit("No healthy response within 20 seconds")
PY
kill -0 "$server_pid"

query='{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}'
call=("${bridge[@]}" call --tool query_metric --args "$query")
step="finance query (expected east=315000)"
result=$("${call[@]}" --user demo-finance-token)
python3 -c 'import json, sys
rows = json.load(sys.stdin)["rows"]
sys.exit(not any(r["region"] == "east" and r["net_revenue"] == 315000 for r in rows))' <<< "$result"

step="intern query (expected denial -32002)"
if error=$("${call[@]}" --user demo-intern-token 2>&1); then
    exit 1
fi
python3 -c 'import json, sys; sys.exit(json.load(sys.stdin)["code"] != -32002)' <<< "$error"

step="verify-audit (expected valid=true)"
audit=$("${bridge[@]}" verify-audit)
python3 -c 'import json, sys; sys.exit(json.load(sys.stdin)["valid"] is not True)' <<< "$audit"
echo "All quickstart checks passed"
