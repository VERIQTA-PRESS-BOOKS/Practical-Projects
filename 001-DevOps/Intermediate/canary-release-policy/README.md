# Evaluate a Canary Release

[Follow the project](https://www.veriqtapress.com/projects/work/canary-release-policy/) on VERIQTA PRESS.

Compare stable and canary measurements, reject missing or invalid evidence, and explain a release decision. Requirements: Python 3.10 or newer; no additional packages, cloud account or running monitoring stack.

```bash
python3 evaluate.py healthy.json
python3 evaluate.py regression.json
python3 tests/verify.py
```

The healthy sample exits 0. The regression sample exits 2. A missing or unreadable input file exits 1. Missing, non-finite, invalid or insufficient measurement values reject the decision with exit 2. The program never deploys, rolls back or changes infrastructure.

## Sample policy

- Stable and canary each need at least 500 requests.
- Both error ratios must be below 0.02 and both p95 durations below 0.3 seconds.
- The canary error ratio may exceed the baseline by at most one percentage point.
- An unhealthy baseline blocks the decision even if the canary looks healthy.

These thresholds illustrate policy logic. Choose actual release criteria from the service’s objectives, traffic and operating context. The offline samples do not establish whether live telemetry is fresh, complete or representative; those checks are needed before using a similar policy in a real delivery system.

## Related reading

The decision logic and sample measurements adapt the release-gate project in [The DevOps Side Project Playbook](https://github.com/VERIQTA-PRESS-BOOKS/Practical-Projects/tree/main/001-DevOps/Notes/06-devops-playbook). This exercise evaluates local JSON data rather than connecting to Prometheus or deploying workloads.

[More intermediate DevOps projects](../README.md) · [DevOps collection](../../README.md)
