import sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
import scan_calm


class Rig:
    def __init__(self):
        self.now, self.media, self.idle = 1000.0, False, 60.0
        self.calm = scan_calm.Calm(lambda: self.media, lambda: self.idle, lambda: self.now)


class ScanCalm(unittest.TestCase):
    def test_a_quiet_phone_with_no_video_may_scan(self):
        self.assertTrue(Rig().calm.ok())

    def test_no_scan_while_a_video_opens_or_plays(self):
        r = Rig(); r.media = True
        self.assertFalse(r.calm.ok())

    def test_no_scan_for_twenty_seconds_after_a_video_stops(self):
        r = Rig(); r.media = True; r.calm.poll(); r.media = False
        r.now += 10; self.assertFalse(r.calm.ok())
        r.now += 11; self.assertTrue(r.calm.ok())

    def test_no_scan_right_after_a_touch(self):
        r = Rig(); r.idle = 2
        self.assertFalse(r.calm.ok())
        r.idle = 8; self.assertTrue(r.calm.ok())

    def test_a_failing_probe_never_blocks_the_scan_forever(self):
        calm = scan_calm.Calm(lambda: 1 / 0, lambda: 'x', lambda: 5.0)
        self.assertTrue(calm.ok())


if __name__ == '__main__':
    unittest.main()
