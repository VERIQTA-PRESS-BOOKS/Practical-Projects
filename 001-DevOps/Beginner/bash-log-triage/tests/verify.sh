#!/usr/bin/env bash
set -eu
export LC_ALL=C
project_dir="$(cd "$(dirname "$0")/.." && pwd)"
test_dir="$(mktemp -d)"
trap 'rm -rf "$test_dir"' EXIT
script="${1:-$project_dir/starter/summarize.sh}"
actual="$(bash "$script" "$project_dir/starter/requests.log")"
expected='requests=12
server_errors=3
server_error_percent=25.00
mean_duration_ms=112.17'
[ "$actual" = "$expected" ]
cp "$project_dir/starter/requests.log" "$test_dir/request sample.log"
[ "$(bash "$script" "$test_dir/request sample.log")" = "$expected" ]
: > "$test_dir/empty.log"
printf '%s\n' 'malformed input' > "$test_dir/invalid.log"
for sample in empty invalid missing; do
  if bash "$script" "$test_dir/$sample.log" > "$test_dir/output" 2>&1; then
    echo "FAIL: accepted $sample input" >&2
    exit 1
  fi
  grep -q ERROR "$test_dir/output"
done
printf '%s\n' '2026-01-01T10:00:00Z GET /health 200 7' > "$test_dir/healthy.log"
bash "$script" "$test_dir/healthy.log" > "$test_dir/output"
grep -q '^server_errors=0$' "$test_dir/output"
grep -q '^server_error_percent=0.00$' "$test_dir/output"
echo 'PASS: fixture, path with spaces, empty, malformed, missing and healthy input.'
