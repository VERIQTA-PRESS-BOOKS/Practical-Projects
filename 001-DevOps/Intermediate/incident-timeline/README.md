# Reconstruct an Incident Timeline

[Follow the project](https://www.veriqtapress.com/projects/work/incident-timeline/) on VERIQTA PRESS.

Bring synthetic logs, cluster events, traces and deployment records into one UTC timeline. Keep each observation tied to its source file, inspect missing evidence and write a careful incident review.

Requirements: Python 3.10 or newer. No cloud account, cluster or additional package is needed for the supplied files.

```bash
python3 timeline.py --logs fixtures/logs --events fixtures/events --traces fixtures/traces --deployments fixtures/deployments --output reports/first-timeline
python3 tests/verify.py
```

Use a new output directory for each run. The supplied inputs produce four normalized observations and no reported evidence gaps. The output directory contains `timeline.json`, `timeline.md`, `timeline.html` and `postmortem.md`. Open the HTML report locally or inspect the JSON and Markdown files. Fill in the incident-review template with your own observations.

Supported input shapes are demonstrated by the fixtures: timezone-aware event records, Kubernetes event/deployment lists and selected OTLP trace fields. This is not a parser for every log or telemetry format. Unsupported or malformed records are reported as evidence gaps. Review those gaps even when the tool produced a report. An existing output directory is not overwritten.

A nearby deployment, event and error can suggest a question to investigate. Their order alone does not establish root cause. The four-record fixture is synthetic, not evidence of a real incident.

## Related reading

The timeline builder and sample evidence are adapted from the incident-replay project in [The DevOps Side Project Playbook](https://github.com/VERIQTA-PRESS-BOOKS/Practical-Projects/tree/main/001-DevOps/Notes/06-devops-playbook). This guide uses the offline evidence workflow, without the live infrastructure setup.

[More intermediate DevOps projects](../README.md) · [DevOps collection](../../README.md)
