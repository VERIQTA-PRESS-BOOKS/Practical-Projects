# Investigate a Request Failure with Bash

Follow the original guide on the VERIQTA PRESS website:
https://www.veriqtapress.com/projects/work/bash-log-triage/

Use Bash, awk, grep, sort, uniq and a text editor on macOS, Linux or Git Bash on Windows. Copy the starter files into a separate exercise directory. Run `bash summarize.sh requests.log`.

The fixture is synthetic. Each line is timestamp, method, path, status and duration in milliseconds, separated by spaces. It is not a parser for arbitrary production logs. The format check is deliberately narrow; it does not validate a timestamp calendar or sanitize logs for publication. Keep real customer logs, credentials and incident records out of this repository.

For the supplied fixture the result is:

```
requests=12
server_errors=3
server_error_percent=25.00
mean_duration_ms=112.17
```

The mean covers all requests. No percentile or root cause is established by this summary. Use the website guide to narrow the evidence and explain its limits.

[More beginner DevOps projects](../README.md) · [DevOps collection](../../README.md)


## Check your working copy

When using a separate practice directory, pass its implementation to the checks shown in the website guide. The tests then exercise your copy rather than silently checking the reference implementation.
