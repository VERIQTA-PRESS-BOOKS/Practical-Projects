import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('compare_costs', PROJECT / 'compare_costs.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CostComparison(unittest.TestCase):
    def test_sample_increase_and_ranking(self):
        rows = json.loads((PROJECT / 'costs.json').read_text())
        report = module.compare(rows, '2026-01-01', '2026-01-08', '2026-01-15')
        before = sum(row['baseline_per_day'] for row in report)
        after = sum(row['recent_per_day'] for row in report)
        self.assertAlmostEqual(float((after - before) / before), 0.4)
        self.assertEqual(report[0]['service'], 'EC2')
        self.assertEqual(len(report), 6)

    def test_unequal_windows(self):
        rows = [{'date': '2026-01-01', 'service': 'EC2', 'owner': 'a', 'usd': '300'}, {'date': '2026-01-31', 'service': 'EC2', 'owner': 'a', 'usd': '70'}]
        report = module.compare(rows, '2026-01-01', '2026-01-31', '2026-02-07')
        self.assertEqual(report[0]['baseline_per_day'], report[0]['recent_per_day'])

    def test_nonpositive_baseline(self):
        rows = [{'date': '2026-01-08', 'service': 'EC2', 'owner': 'a', 'usd': '70'}]
        self.assertIsNone(module.compare(rows, '2026-01-01', '2026-01-08', '2026-01-15')[0]['percent'])

    def test_invalid_input(self):
        for rows in [[], [{'date': '2026-01-01', 'service': 'a', 'owner': 'b', 'usd': 'NaN'}]]:
            with self.assertRaises(ValueError):
                module.compare(rows, '2026-01-01', '2026-01-08', '2026-01-15')
        with self.assertRaises(ValueError):
            module.compare([], '2026-01-08', '2026-01-01', '2026-01-15')

    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'report'
            command = [sys.executable, str(PROJECT / 'compare_costs.py'), str(PROJECT / 'costs.json'), '--start', '2026-01-01', '--split', '2026-01-08', '--end', '2026-01-15', '--output', str(output)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertIn('USD 202.86 to USD 284.00', (output / 'report.md').read_text())
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)


if __name__ == '__main__':
    unittest.main()
