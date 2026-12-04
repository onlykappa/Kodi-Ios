"""The Crew's raw "new version" window is closed when it opens (owner photo, build 980); a read-only add-on is reported once."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
import crew_notice as cn  # noqa: E402


class Hide(unittest.TestCase):
    def test_closes_it_when_it_is_up_and_not_otherwise(self):
        state = {'up': False}
        closed, waits = [], []

        def wait(seconds):
            waits.append(seconds)
            if len(waits) == 2:
                state['up'] = True
            return len(waits) > 5
        cn.hide(lambda: state['up'], lambda: closed.append(1) or state.update(up=False), wait, lambda text: None)
        self.assertEqual(len(closed), 1)

    def test_a_read_only_addon_is_reported_once_and_the_watch_ends(self):
        logs, calls = [], []

        def folder():
            calls.append(1)
            return '/bundle/addons/script.thecrew.artwork'
        original = cn.hook
        cn.hook = lambda path: (_ for _ in ()).throw(PermissionError())
        try:
            cn.watch(folder, lambda s: False, logs.append)
        finally:
            cn.hook = original
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(logs), 1)
        self.assertIn('read-only', logs[0])


if __name__ == '__main__':
    unittest.main()
