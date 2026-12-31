# Investigate a Cloud Cost Increase

[Follow the project](https://www.veriqtapress.com/projects/work/cloud-cost-investigation/) on VERIQTA PRESS.

Compare two periods of synthetic USD cost data, rank the largest daily increases and write an investigation note. Python 3.10 or newer is sufficient; no AWS account, credentials or third-party package is needed.

```bash
python3 compare_costs.py costs.json --start 2026-01-01 --split 2026-01-08 --end 2026-01-15 --output reports/first-comparison
python3 tests/verify.py
```

Use a new output directory for each run. The report lists six service/owner groups, with daily totals of USD 202.86 and USD 284.00. EC2 has the largest increase in this sample. Values are sample costs, not charges from your account.

Periods include their start date and exclude their end date. Amounts are divided by the number of calendar days in each period. Missing records contribute zero, so incomplete exports can understate costs. The tool does not infer whether an absent row represents zero cost or missing evidence. Amounts are interpreted as USD; do not mix currencies.

The review flag uses an illustrative increase of at least USD 1 per day and at least 50 percent, or a nonpositive baseline. It is not a universal anomaly rule or permission to remove a resource. Review usage, ownership, service behaviour and data coverage before proposing a change.

## Related reading

This project adapts the cost-investigation project and synthetic dataset in [The DevOps Side Project Playbook](https://github.com/VERIQTA-PRESS-BOOKS/Practical-Projects/tree/main/001-DevOps/Notes/06-devops-playbook). It runs entirely offline and does not query billing APIs or change cloud resources.

[More intermediate DevOps projects](../README.md) · [DevOps collection](../../README.md)
