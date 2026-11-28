"""ISSUE-512: a race weekend on the game page: results with driver photos, the schedule, standings (real ESPN F1 scoreboard and standings, trimmed)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'migration/bundled-bootstrap/resources/lib')]
import sports_event_detail as ed
import sports_game_feed as feed

load = lambda name: json.loads((ROOT / 'scripts/fixtures' / name).read_text(encoding='utf-8'))
BOARD, TABLE = load('espn_f1_scoreboard.json'), load('espn_f1_standings.json')
D = ed.build(BOARD, TABLE, BOARD['events'][0]['id'])


class Detail(unittest.TestCase):
    def test_sessions_orders_standings_and_information(self):
        self.assertEqual((D['kind'], D['info']['venue'], D['info']['place']), ('racing', 'Lusail International Circuit', 'Lusail, Qatar'))
        self.assertEqual([s['name'] for s in D['sessions']][-2:], ['Qualifying', 'Race'])
        qual = D['sessions'][-2]; self.assertEqual(len(qual['order']), 22); self.assertTrue(all(r['photo'].startswith('https://a.espncdn.com/combiner/i?img=/i/headshots/rpm/') for r in qual['order']))
        self.assertEqual(D['sessions'][-1]['order'], [])                      # the race has not run: no order, nothing invented
        self.assertEqual((D['drivers'][0]['rank'], D['drivers'][0]['points']), (1, '402')); self.assertEqual(len(D['drivers']), ed.MAX_STANDING); self.assertTrue(D['teams'])

    def test_another_event_gives_nothing_and_fetch_never_raises(self):
        self.assertIsNone(ed.build(BOARD, TABLE, 'nope')); self.assertIsNone(ed.build(None, None, '1'))
        def boom(url): raise OSError('x')
        self.assertIsNone(ed.fetch('racing/f1', '1', boom, now=1.0))

    def test_pictures_are_once_each(self):
        urls = ed.pictures(D); self.assertEqual(len(urls), len(set(urls))); self.assertTrue(urls)


class Rows(unittest.TestCase):
    def test_results_show_the_latest_session_in_full_and_the_information_closes_the_tab(self):
        rows = feed.rows(D, 'stats', 'Today at 10:00 AM'); titles = [r['t1'] for r in rows if r['form'] == 'title']
        self.assertEqual(titles[:2], ['Qualifying', 'Practice 3'])
        drivers = [r for r in rows if r['form'] == 'row']; self.assertGreaterEqual(len(drivers), 22 + 5); self.assertEqual(drivers[0]['c7'], '1')
        self.assertEqual([r['form'] for r in rows if r['form'] in ('ginfo', 'info')][0], 'ginfo')
        self.assertEqual(rows[[r['form'] for r in rows].index('ginfo')]['t1'], 'Race Information'); self.assertIn('Location:', rows[-1]['t1'])
        self.assertLessEqual(len(rows), feed.SLOTS)

    def test_schedule_and_standings(self):
        rows = feed.rows(D, 'plays', '', None, lambda start: 'DAY'); status = [r for r in rows if r['form'] == 'status']
        self.assertEqual([r['t1'] for r in status][-1], 'Race'); self.assertTrue(status[-1]['r'].endswith('DAY'))
        rows = feed.rows(D, 'standings'); self.assertEqual([r['t1'] for r in rows if r['form'] == 'title'][:2], ['Drivers', 'Constructors'])

    def test_labels_and_no_results(self):
        self.assertEqual(feed.labels(D)['stats'], 'Results'); self.assertEqual(feed.labels(None)['stats'], 'Stats')
        empty = dict(D, sessions=[], drivers=[], teams=[]); self.assertEqual(feed.rows(empty, 'stats')[0]['t1'], 'No results yet')


if __name__ == '__main__':
    unittest.main()
