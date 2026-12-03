import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'migration', 'bundled-bootstrap', 'resources', 'lib'))
import startup_gate as g


class Gate(unittest.TestCase):
    def test_waits_for_set_up_then_the_quiet_time(self):
        ticks = []
        ready = lambda: len(ticks) >= 5
        self.assertTrue(g.settled(lambda s: ticks.append(s) or False, ready, lambda: None, delay=3))
        self.assertEqual(len(ticks), 7)   # ready from the 5th second, then 3 quiet seconds

    def test_a_sports_page_opened_a_moment_ago_holds_the_work_back(self):
        ticks = []
        age = lambda: 10 if len(ticks) < 20 else 200   # a Sports page was opened 10 s ago, then left alone
        self.assertTrue(g.settled(lambda s: ticks.append(s) or False, lambda: True, age, delay=2))
        self.assertEqual(len(ticks), 21)   # held until the 20th second, then 2 quiet seconds

    def test_it_starts_anyway_after_the_limit(self):
        ticks = []
        self.assertTrue(g.settled(lambda s: ticks.append(s) or False, lambda: False, lambda: None, delay=5, limit=30))
        self.assertEqual(len(ticks), 30)

    def test_an_ending_app_never_starts_the_work(self):
        ran = []
        g.after(lambda s: True, lambda: True, lambda: None, 1, lambda: ran.append(1))()
        self.assertEqual(ran, [])

    def test_after_passes_its_arguments_through(self):
        got = []
        g.after(lambda s: False, lambda: True, lambda: None, 1, lambda *a, **k: got.append((a, k)))(1, 2, x=3)
        self.assertEqual(got, [((1, 2), {'x': 3})])


if __name__ == '__main__':
    unittest.main()
