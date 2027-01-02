"""Run local HTTP integration and response-contract tests."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
IMPLEMENTATION = Path(os.environ['VERIQTA_HEALTH_PROJECT']).resolve() if os.environ.get('VERIQTA_HEALTH_PROJECT') else PROJECT / 'starter'
spec = importlib.util.spec_from_file_location('health_check', IMPLEMENTATION / 'check_health.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class HealthChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen([sys.executable, str(IMPLEMENTATION / 'service.py'), '--port', '0'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        cls.base = cls.server.stdout.readline().strip()
        if not cls.base.startswith('http://127.0.0.1:'):
            cls.server.terminate()
            raise RuntimeError('Local service did not start')

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(timeout=5)
        cls.server.stdout.close()

    def test_healthy_response(self):
        self.assertEqual(checker.check(self.base + '/health'), (0, 'HEALTHY http=200 status=ok'))

    def test_service_failure(self):
        self.assertEqual(checker.check(self.base + '/unhealthy'), (1, 'UNHEALTHY http=503'))

    def test_missing_route(self):
        self.assertEqual(checker.check(self.base + '/missing'), (1, 'UNHEALTHY http=404'))

    def test_wrong_body_contract(self):
        self.assertEqual(checker.check(self.base + '/invalid')[0], 1)

    def test_timeout_is_reported(self):
        with patch('urllib.request.OpenerDirector.open', side_effect=TimeoutError):
            self.assertEqual(checker.check(self.base + '/health')[0], 2)

    def test_remote_target_is_rejected(self):
        self.assertEqual(checker.check('https://example.com/health')[0], 2)

    def test_cli_exit_status(self):
        result = subprocess.run([sys.executable, str(IMPLEMENTATION / 'check_health.py'), self.base + '/unhealthy'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('http=503', result.stdout)


if __name__ == '__main__':
    unittest.main()
