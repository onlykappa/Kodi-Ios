"""ISSUE-647: a debrid link that dies after a seek (range error / early end of file) is reopened once at the saved position, then with a fresh link, then one message. Never a loop."""
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import stream_recovery as r  # noqa: E402


def stamp(when):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(when)) + '.5'


class Rig(object):
    def __init__(self, reopen_ok=True, fresh_ok=True):
        self.calls, self.told, self.lines = [], [], []
        self.reopen_ok, self.fresh_ok = reopen_ok, fresh_ok
        self.rec = r.Recovery(self.reopen, self.fresh, self.told.append, self.lines.append)

    def reopen(self, position):
        self.calls.append(('same', int(position)))
        return self.reopen_ok

    def fresh(self, position):
        self.calls.append(('fresh', int(position)))
        return self.fresh_ok


class Steps(unittest.TestCase):
    def test_a_normal_stop_does_nothing(self):
        rig = Rig()
        self.assertEqual(rig.rec.ended(500, False), '')
        self.assertEqual((rig.calls, rig.told), ([], []))

    def test_a_lost_stream_is_reopened_once_at_the_last_position(self):
        rig = Rig()
        self.assertEqual(rig.rec.ended(1098.4, True), 'reopen')
        self.assertEqual(rig.calls, [('same', 1098)])

    def test_if_the_same_link_dies_again_a_fresh_link_is_tried_at_that_position(self):
        rig = Rig()
        rig.rec.ended(1098, True)
        self.assertEqual(rig.rec.ended(1101, True), 'fresh')
        self.assertEqual(rig.calls, [('same', 1098), ('fresh', 1101)])

    def test_when_the_fresh_link_fails_there_is_one_message(self):
        rig = Rig(fresh_ok=False)
        rig.rec.ended(1098, True)
        self.assertEqual(rig.rec.ended(1101, True), 'message')
        self.assertEqual(rig.told, ['Lost the stream, tap to retry'])

    def test_a_reopen_that_cannot_start_goes_straight_to_the_fresh_link(self):
        rig = Rig(reopen_ok=False)
        self.assertEqual(rig.rec.ended(60, True), 'fresh')
        self.assertEqual(rig.calls, [('same', 60), ('fresh', 60)])

    def test_it_never_loops(self):
        rig = Rig()
        for _ in range(3):
            rig.rec.ended(100, True)
        self.assertEqual(rig.rec.ended(100, True), 'spent')
        self.assertEqual(len(rig.calls), 2)
        self.assertEqual(rig.told, [])

    def test_a_broken_helper_never_raises_and_ends_in_the_message(self):
        def boom(position):
            raise OSError('x')
        told = []
        rec = r.Recovery(boom, boom, told.append)
        self.assertEqual(rec.ended(10, True), 'message')
        self.assertEqual(told, [r.MESSAGE])

    def test_nothing_of_an_address_reaches_the_log(self):
        rig = Rig()
        rig.rec.ended(10, True)
        rig.rec.ended(10, True)
        self.assertFalse(any('http' in line or 'debrid' in line for line in rig.lines))


class LogReader(unittest.TestCase):
    def test_range_error_and_early_eof_are_found_after_the_time(self):
        text = '\n'.join(['%s T:1 error <general>: CCurlFile::CReadState::FillBuffer: Requested range was not delivered by the server(33)' % stamp(1000),
                          "%s T:2 error <general>: CFileCache::Process - x source read didn't return any data before eof!" % stamp(1002)])
        self.assertTrue(r.failure_since(text, 995))
        self.assertTrue(r.failure_since(text, 1001.5))        # the later line counts
        self.assertFalse(r.failure_since(text, 1010))
        self.assertFalse(r.failure_since('nothing here', 0))
        self.assertFalse(r.failure_since(None, 0))


if __name__ == '__main__':
    unittest.main()
