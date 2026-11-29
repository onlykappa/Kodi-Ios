"""The game page's source rows (owner mockup, 2026-11-29): track-record line and dot, chips, Best only from evidence, the order."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_source_rows as rows

NOW = 1_800_000_000.0
H = 3600


class Words(unittest.TestCase):
    def test_how_long_ago(self):
        self.assertEqual([rows.ago_text(s) for s in (5, 300, 2 * H, 30 * H, 3 * 86400)], ['just now', '5 min ago', '2 h ago', 'yesterday', '3 d ago'])

    def test_the_heading(self):
        self.assertEqual(rows.heading_text(True, NOW - 100, NOW), 'Checking…')
        self.assertEqual([rows.heading_text(False, NOW - s, NOW) for s in (2, 130, 2 * H + 5)], ['Based on past plays'] * 3)   # not a test just now
        self.assertEqual(rows.heading_text(False, None, NOW), '')

    def test_the_track_record_line_and_dot(self):
        self.assertEqual(rows.record(None, NOW), ('Checked when played', 'grey'))
        self.assertEqual(rows.record({'ok': 5, 'ok_at': NOW - 2 * H}, NOW), ('Worked 5 of 5', 'green'))
        self.assertEqual(rows.record({'ok': 3, 'fail': 1, 'ok_at': NOW - 30 * H}, NOW), ('Worked 3 of 4', 'green'))
        self.assertEqual(rows.record({'fail': 2, 'fail_at': NOW - H}, NOW), ('Failed 2 of 2', 'red'))
        self.assertEqual(rows.record({'ok': 1, 'fail': 2, 'ok_at': NOW - 5 * H, 'fail_at': NOW - H, 'why': 'stalled twice'}, NOW), ('Worked 1 of 3 · stalled twice', 'orange'))
        self.assertEqual(rows.record({'ok': 1, 'fail': 2, 'ok_at': NOW - H, 'fail_at': NOW - 5 * H}, NOW)[1], 'orange')   # worked last, but mostly failed
        self.assertEqual(rows.record({'ok': 1, 'fail': 8, 'ok_at': NOW - 5 * H, 'fail_at': NOW - H}, NOW), ('Worked 1 of 9', 'orange'))   # no "14 h ago"

    def test_chips_are_measured_or_what_the_addon_reports(self):
        self.assertEqual(rows.chips({'height': 1080, 'fps': 30, 'kbps': 4800}), [('A', '1080p', True), ('B', '30 fps', False), ('C', '4.8 Mbps', False)])
        self.assertEqual(rows.chips({'height': 720}), [('A', '720p', False)])
        self.assertEqual(rows.chips(None, '1080p'), [('A', '1080p', True)]); self.assertEqual(rows.chips(None, ''), [])
        self.assertEqual(rows.chips({'kbps': 900}), [('C', '0.9 Mbps', False)])


class Order(unittest.TestCase):
    S = [{'addon': 'LiveFeeds', 'quality': '480p'}, {'addon': 'Crew MUT', 'quality': ''}, {'addon': '720pStream', 'quality': '720p'}, {'addon': 'Loop ReedStreams', 'quality': ''}]

    def test_nothing_played_means_no_best_and_no_chips_from_measuring(self):
        got = rows.arrange(self.S, {}, NOW)
        self.assertFalse(any(info['best'] for _, info in got)); self.assertEqual({info['status'] for _, info in got}, {'Checked when played'})
        self.assertEqual(len(got), 4)

    def test_the_best_is_the_one_that_worked_with_the_best_record_and_leads(self):
        data = {'720pStream': {'ok': 5, 'ok_at': NOW - 2 * H, 'height': 1080, 'fps': 30, 'kbps': 4800}, 'Crew MUT': {'ok': 3, 'fail': 1, 'ok_at': NOW - 30 * H, 'height': 720},
                'LiveFeeds': {'ok': 1, 'fail': 2, 'ok_at': NOW - 5 * H, 'fail_at': NOW - H, 'why': 'stalled twice', 'height': 480}, 'Loop ReedStreams': {'fail': 2, 'fail_at': NOW - H}}
        got = rows.arrange(self.S, data, NOW)
        self.assertEqual([s['addon'] for s, _ in got][0], '720pStream'); self.assertEqual([info['best'] for _, info in got], [True, False, False, False])
        self.assertEqual(got[-1][0]['addon'], 'Loop ReedStreams')   # a source that only failed is last
        self.assertEqual(got[0][1]['chips'][0], ('A', '1080p', True))

    def test_a_source_that_failed_since_it_last_worked_is_not_best(self):
        data = {'A': {'ok': 4, 'ok_at': NOW - 3 * H, 'fail': 1, 'fail_at': NOW - 600}, 'B': {'ok': 1, 'ok_at': NOW - H}}
        got = rows.arrange([{'addon': 'A'}, {'addon': 'B'}], data, NOW)
        self.assertEqual([s['addon'] for s, _ in got if _['best']], ['B'])

    def test_every_source_comes_back_once(self):
        got = rows.arrange(self.S, {'LiveFeeds': {'ok': 1, 'ok_at': NOW}}, NOW)
        self.assertEqual(sorted(s['addon'] for s, _ in got), sorted(s['addon'] for s in self.S))


if __name__ == '__main__':
    unittest.main()
