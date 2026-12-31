import importlib.util
from pathlib import Path
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('timeline', PROJECT / 'timeline.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class IncidentTimeline(unittest.TestCase):
    def test_sample_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            rows, gaps = module.build({name: PROJECT / 'fixtures' / name for name in ('logs', 'events', 'traces', 'deployments')}, Path(temp) / 'report')
            self.assertEqual(len(rows), 4)
            self.assertEqual(gaps, [])
            self.assertEqual(rows, sorted(rows, key=lambda row: (row['timestamp'], row['source'], row['evidence'])))
            self.assertTrue(all(row['evidence'] for row in rows))

    def test_timezone_normalization(self):
        self.assertEqual(module.timestamp('2026-01-01T01:00:00+01:00'), module.timestamp('2026-01-01T00:00:00Z'))
        with self.assertRaises(ValueError):
            module.timestamp('2026-01-01T00:00:00')
        with self.assertRaises(ValueError):
            module.timestamp(True)

    def test_missing_source_and_escaped_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'logs'
            source.mkdir()
            (source / 'sample.json').write_text('{"timestamp":"2026-01-01T00:00:00Z","event":"<script>alert(1)</script>"}')
            rows, gaps = module.build({'logs': source, 'events': root / 'absent'}, root / 'output')
            self.assertEqual(len(rows), 1)
            self.assertEqual(len(gaps), 1)
            self.assertNotIn('<script>', (root / 'output/timeline.html').read_text())

    def test_bad_record_is_a_gap(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'logs'
            source.mkdir()
            (source / 'bad.json').write_text('{"timestamp":"not-a-time","event":"x"}')
            rows, gaps = module.build({'logs': source}, root / 'output')
            self.assertEqual(rows, [])
            self.assertEqual(len(gaps), 1)

    def test_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileExistsError):
                module.build({}, temp)


if __name__ == '__main__':
    unittest.main()
