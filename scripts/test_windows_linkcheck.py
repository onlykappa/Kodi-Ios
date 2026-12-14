import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/import-overlays/plugin.video.kodi.ios.watch/resources/lib'))
import ios_watch_dialog as d  # noqa: E402


class CappedLinkCheck(unittest.TestCase):
    def setUp(self):
        self.saved = d._link_alive

    def tearDown(self):
        d._link_alive = self.saved

    def test_a_slow_check_does_not_hold_the_open(self):
        d._link_alive = lambda url, timeout=6: (time.sleep(1.5), False)[1]
        began = time.time()
        self.assertTrue(d._alive_capped('http://x', 0.2))
        self.assertLess(time.time() - began, 1.0)

    def test_a_refusal_that_comes_back_in_time_still_says_no(self):
        d._link_alive = lambda url, timeout=6: False
        self.assertFalse(d._alive_capped('http://x', 1.0))

    def test_an_answer_that_comes_back_in_time_is_used(self):
        d._link_alive = lambda url, timeout=6: True
        self.assertTrue(d._alive_capped('http://x', 1.0))


if __name__ == '__main__':
    unittest.main()
