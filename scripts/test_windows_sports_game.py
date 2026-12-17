"""Windows desktop game page (approved board round 3): two columns, centred logos with a letter-badge fallback, shared ids untouched, sources best first with Best / Also good."""
import importlib.util
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
spec = importlib.util.spec_from_file_location('windows_sportsgame', ROOT / 'migration/windows/ui/sportsgame.py')
sg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sg)
import sports_game_page as page  # noqa: E402
import sports_game_feed_page as feed_page  # noqa: E402


class Game(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = sg.build()
        cls.root = ET.fromstring(cls.text.split('\n', 1)[1])
        cls.ids = [c.get('id') for c in cls.root.iter('control') if c.get('id')]

    def test_ids_are_unique_and_the_shared_ones_are_all_there(self):
        self.assertEqual(len(self.ids), len(set(self.ids)))
        shared = [page.BACK, page.REFRESH, page.RETRY, page.SEARCH_RETRY, page.AUTO, page.REMIND, page.REMIND_ON, page.AUTO_SLOW, page.MORE, page.LIST]
        shared += list(feed_page.TAB_IDS.values()) + list(feed_page.QTR_IDS.values())
        for ident in shared:
            self.assertIn(str(ident), self.ids, ident)
        for n in range(page.SLOTS):
            self.assertIn(str(page.SOURCE + n), self.ids)
            self.assertIn(str(sg.PLAY_SOURCE + n), self.ids)

    def test_logos_are_centred_over_the_name_and_record_with_a_letter_badge_fallback(self):
        for side in ('away', 'home'):
            card = sg.team(side, 300)
            nodes = ET.fromstring('<r>%s</r>' % card)
            boxes = {}
            for node in nodes.iter('control'):
                label = (node.findtext('label') or node.findtext('texture') or '')
                if node.get('type') in ('label', 'image') and node.findtext('left'):
                    boxes[label] = (int(node.findtext('left')), int(node.findtext('width')))
            for key in (side + '.crest', side + '.name', side + '.record'):
                match = [v for k, v in boxes.items() if key in k]
                self.assertTrue(match, key)
                self.assertEqual(match[0][0] + match[0][1] / 2, 300, key)   # every one is centred on the same x
            self.assertIn('avatar_s.png', card)          # the round badge
            self.assertIn(side + '.code', card)          # with the team's letters

    def test_refresh_glyph_is_a_real_path(self):
        self.assertIn('extras/portrait/hdr_refresh.png', self.text)

    def test_sources_have_best_and_also_good_and_the_empty_states_say_what_they_mean(self):
        for words in ('Best', 'Also good', 'This game has not started', 'No source for this game yet', 'Remind me', 'Look again', 'Looking for sources'):
            self.assertIn(words, self.text)
        self.assertNotIn('League selection', self.text)

    def test_two_columns_each_with_a_scroll_bar(self):
        self.assertIn(str(sg.LEFT_BAR), self.ids)
        self.assertIn(str(sg.RIGHT_BAR), self.ids)
        self.assertIn(str(sg.RIGHT_LIST), self.ids)


if __name__ == '__main__':
    unittest.main()
