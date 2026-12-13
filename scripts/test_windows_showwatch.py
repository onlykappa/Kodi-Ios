import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/windows/service.kodi.windows.bootstrap'))
import show_watch as sw  # noqa: E402


class Decide(unittest.TestCase):
    def test_episodes_present_is_ok(self):
        self.assertEqual(sw.decide(0, 3, 9, False, False), 'ok')

    def test_waits_for_the_seasons_and_the_list(self):
        self.assertEqual(sw.decide(0, 0, 0, False, False), 'wait')
        self.assertEqual(sw.decide(2, 3, 0, False, False), 'wait')
        self.assertEqual(sw.decide(9, 3, 0, True, False), 'wait')

    def test_recovers_once_after_the_wait(self):
        self.assertEqual(sw.decide(4, 3, 0, False, False), 'wait')          # PC #122: a big season gets longer than 3 s (it fills in 7.5 s)
        self.assertEqual(sw.decide(7, 3, 0, False, False), 'wait')
        self.assertEqual(sw.decide(9, 3, 0, False, False), 'recover')    # PC #133: was 20 s of nothing
        self.assertEqual(sw.decide(30, 3, 0, False, True), 'wait')


if __name__ == '__main__':
    unittest.main()
