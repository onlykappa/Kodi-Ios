import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'migration/windows'
sys.path.insert(0, str(root / 'service.kodi.windows.bootstrap'))
sys.path.insert(0, str(root / 'ui'))
sys.path.insert(0, str(root.parent / 'bundled-bootstrap/resources/lib'))
import tab_rows  # noqa: E402
import home  # noqa: E402


class Fake:
    def __init__(self, playing=False, filled=True, marks=()):
        self.playing, self.filled, self.marks = playing, filled, set(marks)

    def getCondVisibility(self, name):
        if name == 'Player.HasVideo':
            return self.playing
        if name == 'Window.IsActive(home)':
            return self.filled
        return False

    def getInfoLabel(self, name):
        if name == 'Container(5004).NumItems':
            return '21' if self.filled else '0'
        for tab in tab_rows.TABS:
            if name == 'Window(Home).Property(Portrait.Seen.%s)' % tab:
                return '1' if tab in self.marks else ''
        return ''


class TabRows(unittest.TestCase):
    def test_marks_clear_when_a_video_plays(self):
        out = tab_rows.step(Fake(playing=True, marks=('movies', 'tv')), {}, 10)
        self.assertEqual(out, ['ClearProperty(Portrait.Seen.movies,home)', 'ClearProperty(Portrait.Seen.tv,home)'])

    def test_nothing_loads_until_home_has_been_quiet(self):
        state, x = {}, Fake()
        self.assertEqual(tab_rows.step(x, state, 10), [])
        self.assertEqual(tab_rows.step(x, state, 10 + tab_rows.QUIET - 0.1), [])

    def test_one_tab_at_a_time_after_the_quiet_time(self):
        state, x = {}, Fake()
        tab_rows.step(x, state, 10)
        self.assertEqual(tab_rows.step(x, state, 10 + tab_rows.QUIET), ['SetProperty(Portrait.Seen.movies,1,home)'])
        x.marks.add('movies')
        self.assertEqual(tab_rows.step(x, state, 10 + tab_rows.QUIET + 1), [])
        self.assertEqual(tab_rows.step(x, state, 10 + tab_rows.QUIET + tab_rows.GAP), ['SetProperty(Portrait.Seen.tv,1,home)'])

    def test_home_not_filled_resets_the_wait(self):
        state = {}
        tab_rows.step(Fake(), state, 10)
        tab_rows.step(Fake(filled=False), state, 11)
        self.assertEqual(tab_rows.step(Fake(), state, 10 + tab_rows.QUIET), [])


class Gate(unittest.TestCase):
    def test_hidden_tab_rows_have_no_source_until_seen(self):
        """Seen alone gates them (owner 2026-12-17): Home marks both tabs seen as it loads, so the rows have a source before any tab is opened."""
        text = ('<variable name="Portrait_Cache_Row_movies_3"><value condition="Skin.HasSetting(Portrait.FirstCover)"></value></variable>'
                '<variable name="Portrait_Cache_Row_home_1"><value condition="Skin.HasSetting(Portrait.FirstCover)"></value></variable>')
        out = home.lazy_tab_rows(text)
        self.assertIn('Portrait.Seen.movies', out)
        self.assertEqual(out.count('Portrait.Seen'), 1)   # the home row is left alone
        self.assertNotIn('Portrait.Tab', out)             # not gated on the open tab: the rows load before it is opened
        load = home.home_xml(True)
        self.assertEqual(load.count('SetProperty(Portrait.Seen.'), 2 + load.count('onclick>SetProperty(Portrait.Seen.'))   # Home's onload marks both tabs
        self.assertIn('!Window.Previous(fullscreenvideo)', load)   # but not when coming back from a stream
        self.assertEqual(home.lazy_tab_rows(out), out)


if __name__ == '__main__':
    unittest.main()
