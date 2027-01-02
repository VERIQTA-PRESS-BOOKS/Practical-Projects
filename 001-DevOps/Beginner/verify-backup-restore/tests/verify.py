import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
IMPLEMENTATION = Path(os.environ.get('VERIQTA_RESTORE_SCRIPT', str(PROJECT / 'verify_copy.py'))).resolve()
spec = importlib.util.spec_from_file_location('verify_copy', IMPLEMENTATION)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RestoreChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.original = PROJECT / 'fixture'
        self.restored = self.root / 'restored copy'
        shutil.copytree(self.original, self.restored)

    def test_good_copy(self):
        self.assertEqual(module.verify(self.original, self.restored)[0], 0)

    def test_same_size_changed_contents(self):
        path = self.restored / 'service.json'
        path.write_text(path.read_text().replace('revision":1', 'revision":2'))
        self.assertEqual(module.verify(self.original, self.restored)[0], 1)

    def test_missing_file(self):
        (self.restored / 'orders.csv').unlink()
        self.assertEqual(module.verify(self.original, self.restored)[0], 1)

    def test_unexpected_file(self):
        (self.restored / 'extra.txt').write_text('unexpected')
        self.assertEqual(module.verify(self.original, self.restored)[0], 1)

    def test_empty_reference(self):
        empty = self.root / 'empty'
        empty.mkdir()
        self.assertEqual(module.verify(empty, empty)[0], 2)

    def test_symlink_is_rejected(self):
        (self.restored / 'link').symlink_to(self.original / 'orders.csv')
        with self.assertRaises(ValueError):
            module.verify(self.original, self.restored)

    def test_missing_directory_cli(self):
        result = subprocess.run([sys.executable, str(IMPLEMENTATION), str(self.original), str(self.root / 'missing')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)


if __name__ == '__main__':
    unittest.main()
