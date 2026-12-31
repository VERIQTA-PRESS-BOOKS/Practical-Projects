import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('evaluate', PROJECT / 'evaluate.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReleasePolicy(unittest.TestCase):
    def setUp(self):
        self.good = {'requests': 1000, 'error_ratio': 0, 'p95_seconds': 0.1}

    def test_fixtures(self):
        for name, expected in [('healthy.json', True), ('regression.json', False)]:
            data = json.loads((PROJECT / name).read_text())
            self.assertEqual(module.decide(data['v1'], data['v2'])[0], expected)

    def test_insufficient_or_invalid_measurements(self):
        for values in [{'requests': 0}, {'requests': True}, {'requests': 1000.5}, {'error_ratio': math.nan}, {'error_ratio': -0.1}, {'p95_seconds': math.inf}]:
            self.assertFalse(module.decide(self.good, {**self.good, **values})[0])

    def test_missing_measurement(self):
        self.assertFalse(module.decide(self.good, {'requests': 1000})[0])

    def test_unhealthy_baseline(self):
        self.assertFalse(module.decide({**self.good, 'error_ratio': 0.03}, self.good)[0])

    def test_policy_boundaries(self):
        self.assertFalse(module.decide(self.good, {**self.good, 'error_ratio': 0.02})[0])
        self.assertFalse(module.decide(self.good, {**self.good, 'p95_seconds': 0.3})[0])
        self.assertFalse(module.decide(self.good, {**self.good, 'error_ratio': 0.011})[0])
        self.assertTrue(module.decide(self.good, {**self.good, 'error_ratio': 0.01})[0])

    def test_cli_codes(self):
        for name, expected in [('healthy.json', 0), ('regression.json', 2), ('missing.json', 1)]:
            result = subprocess.run([sys.executable, str(PROJECT / 'evaluate.py'), str(PROJECT / name)], capture_output=True, text=True)
            self.assertEqual(result.returncode, expected)
            self.assertIn('passed', json.loads(result.stdout))


if __name__ == '__main__':
    unittest.main()
