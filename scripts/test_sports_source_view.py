"""The game page's streams section as the approved mockup shows it (docs/design/sports-streams-mockups.html)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_source_check as check  # noqa: E402
import sports_source_view as v  # noqa: E402

NOW = 1000.0


def src(i, quality='', viewers=0, route=''):
    s = {'id': 'id%d' % i, 'addon': route or 'own', 'quality': quality, 'viewers': viewers, 'play': '{}'}
    if route:
        s['play'] = '{"e": "%s"}' % route
    return s


def ok(s, kbps, height=1080, state=None):
    return {'state': state or check.WORKING, 'height': height, 'kbps': kbps, 'ratio': 1.0, 'at': NOW}


def results(*pairs):
    return {check.source_key(s): r for s, r in pairs}


class View(unittest.TestCase):
    def test_nothing_found_searching_is_a_finding_button(self):
        out = v.build([], {}, NOW, None, False, True, searching=True)
        self.assertEqual((out['action'], out['action_text']), ('finding', 'Finding a good stream'))
        self.assertEqual(out['rows'], [])

    def test_nothing_found_not_searching_shows_nothing(self):
        self.assertEqual(v.build([], {}, NOW, None, False, True)['action'], '')

    def test_bar_thresholds(self):
        self.assertEqual([v.bars_for(k) for k in (0, 500, 1999, 2000, 3999, 4000, 9000)], [0, 1, 1, 2, 2, 3, 3])

    def test_fast_stream_turns_play_on_and_is_best(self):
        a, b = src(1, '720p'), src(2, '1080p')
        out = v.build([a, b], results((a, ok(a, 2500, 720)), (b, ok(b, 6100, 1080))), NOW, NOW, False, True)
        self.assertEqual(out['action'], 'play')
        self.assertIn('1080p', out['note'])
        self.assertIn('6.1 Mb/s', out['note'])
        self.assertEqual(out['rows'][out['best']]['title'], '1080p')

    def test_viewers_rank_streams_of_the_same_speed(self):
        a, b = src(1, '1080p', viewers=10), src(2, '1080p', viewers=900)
        out = v.build([a, b], results((a, ok(a, 6000)), (b, ok(b, 6000))), NOW, NOW, False, True)
        self.assertEqual(out['rows'][0]['meta'], '6.0 Mb/s · 900 watching')

    def test_only_slow_streams_after_the_wait_offer_play_anyway(self):
        a = src(1, '480p')
        out = v.build([a], results((a, ok(a, 600, 480, check.SLOW))), NOW, NOW - v.SLOW_AFTER - 1, False, True)
        self.assertEqual((out['action'], out['action_text'], out['note_tone']), ('slow', 'Play anyway', 'slow'))
        self.assertEqual(out['rows'][0]['bars'], 1)

    def test_slow_stream_before_the_wait_keeps_looking(self):
        a, b = src(1, '480p'), src(2, '720p')
        out = v.build([a, b], results((a, ok(a, 600, 480, check.SLOW))), NOW, NOW - 3, True, True)
        self.assertEqual(out['action'], 'finding')

    def test_dead_streams_are_not_listed(self):
        a, b = src(1, '720p'), src(2, '720p')
        out = v.build([a, b], results((a, {'state': check.DEAD}), (b, ok(b, 3000, 720))), NOW, NOW, False, True)
        self.assertEqual(len(out['rows']), 1)

    def test_unmeasured_streams_show_claims_only_and_no_bars(self):
        a = src(1, '1080p', viewers=120, route='TheCrewRoute')
        out = v.build([a], {}, NOW, NOW, False, True)
        row = out['rows'][0]
        self.assertEqual((row['pill'], row['bars'], row['meta']), ('ready', 0, '120 watching'))
        self.assertEqual(out['action'], 'play')

    def test_unknown_values_are_left_out_not_made_up(self):
        a = src(1, '', route='TheLoopRoute')
        row = v.build([a], {}, NOW, NOW, False, True)['rows'][0]
        self.assertEqual((row['meta'], row['kbps']), ('', 0))

    def test_no_source_names_in_rows(self):
        a = src(1, '1080p', route='TheCrewRoute')
        row = v.build([a], {}, NOW, NOW, False, True)['rows'][0]
        text = ' '.join(str(row[k]) for k in ('title', 'meta'))
        self.assertNotIn('Crew', text)
        self.assertNotIn('Loop', text)

    def test_long_list_shows_three_then_more_then_all(self):
        s = [src(i, '720p') for i in range(8)]
        r = results(*[(x, ok(x, 3000 - i, 720)) for i, x in enumerate(s)])
        collapsed = v.build(s, r, NOW, NOW, False, True)
        self.assertEqual((len(collapsed['shown']), collapsed['more']), (3, 'Show 5 more'))
        full = v.build(s, r, NOW, NOW, False, True, expanded=True)
        self.assertEqual((len(full['shown']), full['more']), (8, 'Show fewer'))

    def test_checking_row_then_waiting_rows(self):
        s = [src(i, '720p') for i in range(3)]
        out = v.build(s, {}, NOW, NOW, True, True)
        self.assertEqual([r['pill'] for r in out['rows']], ['checking', 'waiting', 'waiting'])
        self.assertEqual(out['action'], 'finding')


if __name__ == '__main__':
    unittest.main()
