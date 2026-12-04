import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
sys.dont_write_bytecode = True
import jet_dialog_hider as hider


class Hide(unittest.TestCase):
    def make(self, visible, heading):
        closed = []
        return hider.Hider(lambda: visible, lambda: heading, lambda: closed.append(1)), closed

    def test_a_jetextractors_box_is_closed(self):
        h, closed = self.make(True, 'JetExtractor: LiveFeeds')
        self.assertTrue(h.tick())
        self.assertEqual(len(closed), 1)

    def test_other_progress_boxes_are_left_alone(self):
        for heading in ('Downloading update', 'Play on TV', 'Checking available sources', ''):
            h, closed = self.make(True, heading)
            self.assertFalse(h.tick())
            self.assertEqual(closed, [])

    def test_nothing_happens_when_no_box_is_up_or_kodi_errors(self):
        h, closed = self.make(False, 'JetExtractor: x')
        self.assertFalse(h.tick())
        bad = hider.Hider(lambda: 1 / 0, lambda: '', lambda: None)
        self.assertFalse(bad.tick())

class OriginBox(unittest.TestCase):
    def make(self, visible, heading, text):
        closed = []
        return hider.OriginBoxHider(lambda: visible, lambda: heading, lambda: text, lambda: closed.append(1)), closed

    def test_the_unofficial_repository_box_is_closed(self):
        h, closed = self.make(True, 'The Loop', 'This addon was installed by an unofficial repository. Repo Used: b6a50484')
        self.assertTrue(h.tick())
        self.assertEqual(len(closed), 1)

    def test_other_ok_boxes_are_left_alone(self):
        for heading, text in (('The Loop', 'Something else'), ('Download not available', 'unofficial repository'), ('', '')):
            h, closed = self.make(True, heading, text)
            self.assertFalse(h.tick())
            self.assertEqual(closed, [])
        h, closed = self.make(False, 'The Loop', 'unofficial repository')
        self.assertFalse(h.tick())

if __name__ == '__main__':
    unittest.main()
