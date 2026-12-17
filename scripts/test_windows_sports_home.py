"""Windows desktop Sports home (approved board round 3b): one Live Now box with the count, Leagues a plain tile, Refresh beside Edit, Finished today."""
import importlib.util
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap'))
import sports as ctl  # noqa: E402

spec = importlib.util.spec_from_file_location('windows_sports', ROOT / 'migration/windows/ui/sports.py')
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)

NOW = 1763316000
OVERVIEW = {'updated': NOW, 'live': 8, 'live_sports': ['Basketball'], 'next': NOW + 3600, 'more_today': 3, 'leagues': 18, 'finished_today': 21}


class Props(unittest.TestCase):
    def props(self, **over):
        overview = dict(OVERVIEW, **over)
        return ctl.desk_props(ctl.props_for(overview, NOW, 0), overview, NOW, 0)

    def test_live_now_is_one_box_with_the_count(self):
        p = self.props()
        self.assertEqual((p['live.title'], p['live.detail']), ('8 games on', 'Tap to see them all'))
        self.assertEqual(self.props(live=1)['live.title'], '1 game on')

    def test_nothing_live_still_opens_live_now(self):
        p = self.props(live=0, live_sports=[])
        self.assertEqual(p['live.title'], 'Nothing live right now')
        self.assertTrue(p['live.detail'].endswith('Tap to open anyway.'))

    def test_leagues_tile_and_finished_today(self):
        p = self.props()
        self.assertEqual(p['lg.d1'], '18 leagues · pick one to see only its games')
        self.assertEqual(p['fin.count'], '21 games')

    def test_updating_does_not_show_last_seen_games_as_live(self):
        old = ctl.DESK
        ctl.DESK = True
        try:
            p = ctl.props_updating(self.props())
        finally:
            ctl.DESK = old
        self.assertEqual((p['live.mode'], p['sub']), ('idle', 'Updating…'))


class Page(unittest.TestCase):
    def test_refresh_button_beside_edit_and_finished_row(self):
        text = ui.xml()
        root = ET.fromstring(text)
        ids = [c.get('id') for c in root.iter('control') if c.get('id')]
        self.assertIn(str(ctl.sp.REFRESH), ids)
        self.assertIn('hdr_refresh.png', text)
        self.assertIn('fin.count', text)
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == '__main__':
    unittest.main()
