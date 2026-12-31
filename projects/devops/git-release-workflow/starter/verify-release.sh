#!/usr/bin/env bash
# Original VERIQTA PRESS teaching example: format checks, not production approval.
set -eu
manifest="${1:-release.conf}"
if [ ! -f "$manifest" ]; then
  echo "FAIL: manifest file not found: $manifest" >&2
  exit 1
fi
check_field() {
  key="$1"
  pattern="$2"
  count=$(grep -c "^${key}=" "$manifest" || true)
  if [ "$count" != "1" ] || ! grep -Eq "$pattern" "$manifest"; then
    echo "FAIL: invalid or duplicate $key field" >&2
    exit 1
  fi
}
check_field app_name '^app_name=[a-z][a-z0-9-]*$'
check_field version '^version=[0-9]+\.[0-9]+\.[0-9]+$'
check_field environment '^environment=(development|staging|production)$'
echo "PASS: release manifest format is valid."
