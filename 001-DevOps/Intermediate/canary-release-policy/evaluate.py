"""Evaluate stable and canary measurements against a sample release policy."""
import argparse
import json
import math
from pathlib import Path


def decide(stable, canary, minimum=500):
    if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum <= 0:
        raise ValueError('Minimum traffic must be a positive integer.')
    for name, data in [('stable', stable), ('canary', canary)]:
        if not isinstance(data, dict):
            return False, f'{name}: measurements must be an object'
        for key in ('requests', 'error_ratio', 'p95_seconds'):
            value = data.get(key)
            if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
                return False, f'{name}: missing or non-finite {key}'
        if not isinstance(data['requests'], int) or data['requests'] < minimum:
            return False, f'{name}: insufficient or invalid traffic count'
        if not 0 <= data['error_ratio'] <= 1 or data['p95_seconds'] < 0:
            return False, f'{name}: invalid measurement'
    if stable['error_ratio'] >= 0.02 or stable['p95_seconds'] >= 0.3:
        return False, 'Baseline unhealthy: pause the release and investigate.'
    if canary['error_ratio'] >= 0.02 or canary['p95_seconds'] >= 0.3:
        return False, 'Canary exceeds the sample error or latency limit.'
    if canary['error_ratio'] - stable['error_ratio'] > 0.01:
        return False, 'Canary regression exceeds one percentage point.'
    return True, 'Canary meets the sample release policy.'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('measurements', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.measurements.read_text())
        passed, reason = decide(data['v1'], data['v2'])
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'passed': False, 'reason': f'Input error: {error}'}))
        return 1
    print(json.dumps({'passed': passed, 'reason': reason, 'measurements': data}, indent=2))
    return 0 if passed else 2


if __name__ == '__main__':
    raise SystemExit(main())
