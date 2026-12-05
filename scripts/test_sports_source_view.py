"""The game page's sources as the round-four mockup shows them (owner, 2026-12-05)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_source_view as v  # noqa: E402

NOW = 1000.0


def src(i, name='Stream', quality=''):
    return {'id': i, 'addon': name, 'quality': quality, 'play': '{}'}


def res(state, height=0, why=''):
    return {'state': state, 'height': height, 'kbps': 0, 'ratio': 1.0, 'why': why, 'at': NOW}


class View(unittest.TestCase):
    def test_nothing_found_yet_is_a_loading_button_only(self):
        out = v.build([], {}, NOW, None, False, True, searching=True)
        self.assertEqual((out['action'], out['action_text']), ('finding', 'Finding sources'))
        self.assertEqual(out['rows'], [])

    def test_nothing_found_and_not_searching_shows_nothing(self):
        self.assertEqual(v.build([], {}, NOW, None, False, True)['action'], '')

    def test_checking_first_one(self):
        out = v.build([src(1), src(2), src(3)], {}, NOW, NOW - 2, True, True)
        self.assertEqual((out['action'], out['action_text']), ('checking', 'Checking sources · 1 of 3'))
        self.assertEqual([r['pill'] for r in out['rows']], ['checking', 'waiting', 'waiting'])
        self.assertEqual([r['name'] for r in out['rows']], ['Source 1', 'Source 2', 'Source 3'])

    def test_checking_second_one_shows_what_the_first_measured(self):
        out = v.build([src(1), src(2), src(3)], {'1': res('working', 720)}, NOW, NOW - 4, True, True)
        self.assertEqual(out['action_text'], 'Checking sources · 2 of 3')
        self.assertEqual([(r['pill'], r['quality']) for r in out['rows']], [('ready', '720p'), ('checking', ''), ('waiting', '')])

    def test_sorted_by_measure_once_checked_and_play_appears(self):
        results = {'1': res('working', 720), '2': res('slow', 720), '3': res('working', 1080)}
        out = v.build([src(1), src(2), src(3)], results, NOW, NOW - 9, False, True, finished=True)
        self.assertEqual(out['action'], 'play')
        self.assertEqual([r['source']['id'] for r in out['rows']], [3, 1, 2])
        self.assertEqual([r['name'] for r in out['rows']], ['Source 1', 'Source 2', 'Source 3'])
        self.assertTrue(out['rows'][0]['moved'])
        self.assertEqual(out['rows'][0]['quality'], '1080p')
        self.assertEqual(out['order'][0]['id'], 3)

    def test_play_waits_no_longer_than_settle(self):
        out = v.build([src(1), src(2)], {}, NOW, NOW - v.SETTLE - 1, True, True)
        self.assertEqual(out['action'], 'play')

    def test_failed_row_says_why_and_sorts_last(self):
        results = {'1': res('dead', why='no answer (404)'), '2': res('working', 720), '3': res('working', 480)}
        out = v.build([src(1), src(2), src(3)], results, NOW, NOW - 9, False, True, finished=True)
        self.assertEqual(out['rows'][-1]['pill'], 'failed')
        self.assertEqual(out['rows'][-1]['why'], 'No stream came back')

    def test_unchecked_sources_play_in_guess_order_after_measured_ones(self):
        results = {'2': {'state': 'untested', 'why': 'checked when played', 'at': NOW}}
        out = v.build([src(1), src(2), src(3)], results, NOW, NOW - 9, False, True, finished=True)
        self.assertEqual([r['pill'] for r in out['rows']], ['notchecked'] * 3)
        self.assertEqual([r['source']['id'] for r in out['rows']], [1, 2, 3])

    def test_checker_done_with_nothing_checkable_does_not_leave_a_loading_button(self):
        out = v.build([src(1), src(2)], {}, NOW, NOW - 2, False, True, finished=True)
        self.assertEqual(out['action'], 'play')

    def test_page_that_does_not_check_shows_play_at_once(self):
        out = v.build([src(1), src(2)], {}, NOW, NOW, False, False)
        self.assertEqual((out['action'], out['bar']), ('play', 0))

    def test_top_three_and_show_more(self):
        sources = [src(i) for i in range(1, 8)]
        out = v.build(sources, {}, NOW, NOW - 20, False, False)
        self.assertEqual((len(out['shown']), out['more'], out['count']), (3, 'Show more sources · 4', 'Top 3'))
        out = v.build(sources, {}, NOW, NOW - 20, False, False, expanded=True)
        self.assertEqual((len(out['shown']), out['more'], out['count']), (7, 'Show fewer', '7'))

    def test_no_provider_name_leaks_into_a_row(self):
        out = v.build([src(1, 'The Crew Sports'), src(2, 'Loop NBA')], {}, NOW, NOW - 20, False, False)
        for r in out['rows']:
            self.assertNotIn('Crew', r['name'] + r['quality'] + r['why'])
            self.assertNotIn('Loop', r['name'] + r['quality'] + r['why'])


if __name__ == '__main__':
    unittest.main()
