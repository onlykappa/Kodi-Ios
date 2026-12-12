import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/windows/service.kodi.windows.bootstrap'))
import trail  # noqa: E402


class FakeXbmc:
    def __init__(self, states):
        self.states = list(states)
        self.current = self.states[0]

    def getInfoLabel(self, name):
        return {'System.CurrentWindow': self.current[0], 'System.CurrentControlID': self.current[1]}[name]

    def getCondVisibility(self, name):
        return name == 'System.HasActiveModalDialog' and self.current[2]


class FakeMonitor:
    def __init__(self, xbmc):
        self.xbmc = xbmc
        self.ticks = 0

    def waitForAbort(self, seconds):
        self.ticks += 1
        if self.xbmc.states:
            self.xbmc.current = self.xbmc.states.pop(0)
            return False
        return True


class Trail(unittest.TestCase):
    def test_logs_each_change_once_and_only_ids(self):
        xbmc = FakeXbmc([('Settings', '9001', False), ('Settings', '9001', False), ('Settings', '9611', False), ('Settings', '9611', True)])
        monitor = FakeMonitor(xbmc)
        lines = []
        clock = iter(range(1000)).__next__
        trail.run(xbmc, monitor, lines.append, clock=lambda: clock() * 1.0)
        self.assertEqual(len(lines), 3)
        self.assertIn('focus 9611', lines[1])
        self.assertIn('a dialog on top', lines[2])


if __name__ == '__main__':
    unittest.main()
