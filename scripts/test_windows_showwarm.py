import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/windows/service.kodi.windows.bootstrap'))
import hometop  # noqa: E402
import show_warm as sw  # noqa: E402


def show(tmdb):
    return {'info': {'mediatype': 'tvshow'}, 'ids': {'tmdb': tmdb}}


class Shows(unittest.TestCase):
    def test_first_shows_of_each_row_without_duplicates_or_movies(self):
        rows = [[show('1'), {'info': {'mediatype': 'movie'}, 'ids': {'tmdb': '9'}}, show('2')], [show('2'), show('3')]]
        self.assertEqual(sw.shows(rows), ['1', '2', '3'])
        self.assertEqual(sw.shows(rows, limit=2), ['1', '2'])

    def test_first_season_skips_specials(self):
        files = [{'season': 0, 'file': 'sp'}, {'season': 2, 'file': 'b'}, {'season': 1, 'file': 'a'}]
        self.assertEqual(sw.first_season(files), 'a')
        self.assertEqual(sw.first_season([{'season': 0, 'file': 'sp'}]), '')


class Run(unittest.TestCase):
    def test_warms_once_then_remembers(self):
        asked = []

        def rpc(path):
            asked.append(path)
            return [{'season': 1, 'file': 'S1'}] if 'seasons' in path else [{}] * 5
        with tempfile.TemporaryDirectory() as profile:
            self.assertEqual(sw.run(['7'], profile, rpc, lambda t: False, lambda: False), 1)
            self.assertEqual(len(asked), 2)
            self.assertEqual(sw.run(['7'], profile, rpc, lambda t: False, lambda: False), 0)

    def test_stops_while_a_video_plays(self):
        with tempfile.TemporaryDirectory() as profile:
            self.assertEqual(sw.run(['7'], profile, lambda p: [], lambda t: False, lambda: True), 0)


class HomeTop(unittest.TestCase):
    def test_each_tab_gets_its_own_hero(self):
        class X:
            def __init__(self, tab):
                self.tab, self.done = tab, []

            def getInfoLabel(self, label):
                return self.tab

            def executebuiltin(self, command):
                self.done.append(command)
        for tab, want in (('', 'SetFocus(4001)'), ('movies', 'SetFocus(14001)'), ('tv', 'SetFocus(24001)')):
            x = X(tab)
            hometop.run(x)
            self.assertEqual(x.done, [want])


class DownloadSheet(unittest.TestCase):
    def test_the_download_sheet_is_drawn_whole_so_its_buttons_are_on_screen(self):
        """PC #119 T103-T108: Pause / Cancel were below the 1080 screen."""
        import importlib.util
        spec = importlib.util.spec_from_file_location('column', Path(__file__).resolve().parents[1] / 'migration/windows/ui/column.py')
        column = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(column)
        self.assertTrue(column.PAGES['IOSLibraryItem.xml'].get('fit'))
        xml = ('<window><controls><control type="button" id="9201"><left>0</left><top>1932</top><width>10</width><height>134</height></control></controls></window>')
        out = column.wrap(xml, fit=True)
        self.assertIn('effect="zoom"', out)
        self.assertLessEqual((1932 + 134) * float(re.search(r'start="([\d.]+)"', out).group(1)) / 100, 1080.5)


if __name__ == '__main__':
    unittest.main()
