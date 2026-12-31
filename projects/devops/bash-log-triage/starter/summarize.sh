#!/usr/bin/env bash
# Original VERIQTA PRESS example. Input is a synthetic five-field format.
set -eu
export LC_ALL=C
log_file="${1:-requests.log}"
if [ ! -f "$log_file" ] || [ ! -r "$log_file" ]; then
  echo "ERROR: supply a readable log file." >&2
  exit 1
fi
awk '
  NF != 5 || $1 !~ /^[0-9T:Z-]+$/ || $2 !~ /^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)$/ || $3 !~ /^\// || $4 !~ /^[1-5][0-9][0-9]$/ || $5 !~ /^[0-9]+$/ { invalid++; next }
  { total++; duration += $5; if ($4 >= 500 && $4 < 600) errors++ }
  END {
    if (invalid) { print "ERROR: invalid log row(s): " invalid; exit 2 }
    if (!total) { print "ERROR: no request rows."; exit 2 }
    printf "requests=%d\nserver_errors=%d\nserver_error_percent=%.2f\nmean_duration_ms=%.2f\n", total, errors, 100*errors/total, duration/total
  }
' "$log_file"
