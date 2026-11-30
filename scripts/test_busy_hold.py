"""The loading circle stays while the Download page waits for the episode list (owner, 2026-11-30). No Kodi."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOT = ROOT / 'migration/bundled-bootstrap'
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOT / 'resources/lib'))
import busy_hold as bh  # noqa: E402
import busy_watchdog as bw  # noqa: E402


class Window:
    def __init__(self):
        self.p = {}

    def setProperty(self, k, v):
        self.p[k] = v

    def getProperty(self, k):
        return self.p.get(k, '')

    def clearProperty(self, k):
        self.p.pop(k, None)


class Hold(unittest.TestCase):
    def test_a_fresh_hold_counts_and_expires_by_itself(self):
        w = Window()
        self.assertFalse(bh.held(w))
        bh.hold(w, now=100)
        self.assertTrue(bh.held(w, now=150))
        self.assertFalse(bh.held(w, now=100 + bh.MAX + 1))
        bh.hold(w, now=100)
        bh.release(w)
        self.assertFalse(bh.held(w, now=101))

    def test_the_watchdog_leaves_a_held_circle_alone(self):
        w = Window()
        closed, clock = [], [0.0]
        dog = bw.Watchdog(lambda name: name == 'busydialognocancel', lambda: bh.held(w, now=clock[0]), closed.append, clock=lambda: clock[0])
        bh.hold(w, now=0)
        for t in (0, 3, 10, 40):
            clock[0] = t
            dog.tick()
        self.assertEqual(closed, [])
        clock[0] = 200       # the hold ran out (a page that crashed): the circle goes
        dog.tick()
        clock[0] = 203
        dog.tick()
        self.assertEqual(closed, ['busydialognocancel'])

    def test_the_download_page_and_the_service_use_it(self):
        self.assertIn('busy_hold', (BOOT / 'download.py').read_text())
        self.assertIn("__import__('busy_hold').held", (BOOT / 'service.py').read_text())
        page = (BOOT / 'download.py').read_text()
        a = page.index("'directory':dl.season_path(tmdb,season),'media':'video','properties':['episode','title']}")
        self.assertIn('waiting(True)', page[a - 400:a])


if __name__ == '__main__':
    unittest.main()
