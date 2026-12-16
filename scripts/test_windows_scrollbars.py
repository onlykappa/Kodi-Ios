import sys
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'migration/windows/ui'))
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import column  # noqa: E402
import portrait  # noqa: E402
import show  # noqa: E402
import libraryshow  # noqa: E402


def bound(root):
    bars = {n.get('id') for n in root.iter('control') if n.get('type') == 'scrollbar'}
    return {n.get('id'): n.findtext('pagecontrol') for n in root.iter('control') if n.findtext('pagecontrol') in bars}


class Scrollbars(unittest.TestCase):
    def test_show_page_results_list_and_grid_have_a_bar(self):
        page = column.wrap(portrait.video_nav('<window><defaultcontrol>50</defaultcontrol><controls/></window>'), heights={9900: 1080, 60: 1080, 52: 1080}, top=9002)
        root = ET.fromstring(show.place(page))
        self.assertEqual(bound(root).get('60'), '9990')     # episodes page: the bar follows the episode list, not the page
        self.assertEqual(bound(root).get('51'), '9991')       # search results and Library lists
        self.assertEqual(bound(root).get('53'), '9992')       # poster and genre grid
        for ident in ('9990', '9991', '9992'):
            bar = next(n for n in root.iter('control') if n.get('id') == ident)
            self.assertEqual(bar.findtext('orientation'), 'vertical')
            self.assertTrue(bar.findtext('visible'))
        self.assertEqual(show.add_bars(root), 0)               # a second run adds nothing

    def test_library_show_page_has_a_bar(self):
        root = ET.fromstring(libraryshow.xml().split('?>', 1)[1])
        self.assertEqual(list(bound(root).values()), [str(libraryshow.BAR)])

    def test_focus_alarms_do_not_run_again_when_a_video_stops(self):
        page = column.wrap(portrait.video_nav('<window><defaultcontrol>50</defaultcontrol><controls/></window>'), heights={9900: 1080, 60: 1080, 52: 1080}, top=9002)
        loads = [n for n in ET.fromstring(show.place(page)).findall('onload') if 'KodiWinTop' in (n.text or '') or 'showtop' in (n.text or '')]
        self.assertEqual(len(loads), 3)
        for n in loads:
            self.assertIn('Window.Previous(fullscreenvideo)', n.get('condition'))


if __name__ == '__main__':
    unittest.main()
