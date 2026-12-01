#!/bin/bash
# Start library servers as local streamable-http endpoints, one per port, and stop them all on Ctrl+C.
#
#   ./run_servers.sh                 # every server tagged "data" in catalog.json
#   ./run_servers.sh analysis        # every server with that tag (data / analysis / trial / tutorial / cosmology / physics)
#   ./run_servers.sh sn gaia         # these catalog ids
#
# Endpoints: http://127.0.0.1:<port>/mcp   Logs: ./logs/<server>.log
cd "$(dirname "$0")"
LIB="$PWD"
mkdir -p logs

# ids -> "dir port prefix" lines, from catalog.json (local servers only)
SELECT="${*:-data}"
LINES=$(python3 - "$SELECT" <<'EOF'
import json, sys
want = sys.argv[1].split()
tags = {"data", "analysis", "trial", "tutorial", "cosmology", "physics"}
for s in json.load(open("catalog.json"))["servers"]:
    if not s.get("dir") or not s.get("port") or s.get("kind") == "library":
        continue
    hit = any(w in s.get("tags", []) for w in want if w in tags) or s["id"] in want
    if hit:
        print(s["dir"], s["port"], s.get("prefix", s["id"]))
EOF
)
[ -z "$LINES" ] && { echo "No local servers match: $SELECT"; exit 1; }

PIDS=()
cleanup() {
  echo; echo "Stopping servers..."
  for pid in "${PIDS[@]}"; do kill "$pid" 2>/dev/null; done
  wait 2>/dev/null
  echo "All stopped."
  exit 0
}
trap cleanup INT TERM

echo "Starting servers (Ctrl+C stops all):"
while read -r dir port prefix; do
  (cd "$LIB/$dir" && exec ./run_server.sh --transport streamable-http --port "$port") > "logs/$dir.log" 2>&1 &
  PIDS+=($!)
  printf "  %-12s http://127.0.0.1:%s/mcp   (%s, log: logs/%s.log)\n" "$prefix" "$port" "$dir" "$dir"
done <<< "$LINES"

# report which endpoints came up
sleep 6
echo
while read -r dir port prefix; do
  if curl -s -o /dev/null -m 3 -X POST "http://127.0.0.1:$port/mcp" -H 'Content-Type: application/json' \
       -H 'Accept: application/json, text/event-stream' -d '{}'; then
    printf "  %-12s up\n" "$prefix"
  else
    printf "  %-12s NOT RESPONDING - see logs/%s.log\n" "$prefix" "$dir"
  fi
done <<< "$LINES"
echo
echo "Running. Press Ctrl+C to stop all."
wait
