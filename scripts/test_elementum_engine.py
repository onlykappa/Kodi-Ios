"""The download engine that could not open its port is reported at once, not after 45 s (owner log f5a1b4a0, 2026-11-30). No Kodi."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import elementum_engine as ee  # noqa: E402

PANIC = '[31mERRO  exit  ▶ PanicWithCode  Panic: listen tcp :65220: bind: address already in use'


class Engine(unittest.TestCase):
    def test_the_panic_in_the_engines_log_is_recognised(self):
        self.assertTrue(ee.port_busy(PANIC))
        self.assertFalse(ee.port_busy('INFO main Starting HTTP server at :65220'))
        self.assertFalse(ee.port_busy('Panic: listen tcp :9999: bind: address already in use PanicWithCode'))

    def test_ensure_gives_up_at_once_when_the_engine_died_at_its_start(self):
        waits = []
        got = ee.ensure(lambda: None, lambda: waits.append(1) or False, is_running=lambda: False, attempts=45, failed=lambda: True)
        self.assertFalse(got)
        self.assertEqual(waits, [])

    def test_ensure_still_waits_for_a_slow_engine(self):
        calls = []
        ready = lambda: len(calls) >= 3
        got = ee.ensure(lambda: None, lambda: calls.append(1) or False, is_running=ready, attempts=45)
        self.assertTrue(got)

    def test_died_at_start_reads_the_end_of_the_log(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'elementum.log'
            path.write_text('x' * 100000 + PANIC)
            self.assertTrue(ee.died_at_start(str(path)))
            path.write_text('all well\n')
            self.assertFalse(ee.died_at_start(str(path)))
        self.assertFalse(ee.died_at_start('/no/such/elementum.log'))


if __name__ == '__main__':
    unittest.main()
