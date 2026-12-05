"""Picking sports sources before they are checked, then ranking by what the check found (owner, 2026-12-05)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_source_rank as r  # noqa: E402

MASTER = '#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=900000,RESOLUTION=640x360\na.m3u8\n#EXT-X-STREAM-INF:BANDWIDTH=4500000,AVERAGE-BANDWIDTH=4000000,RESOLUTION=1920x1080\nb.m3u8\n'
MEDIA = '#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\n1.ts\n#EXTINF:6,\n2.ts\n'


def s(i, name='Stream'):
    return {'id': i, 'name': name}


class Guess(unittest.TestCase):
    def test_viewers_read(self):
        self.assertEqual(r.viewers(s(1, 'Stream 2 [English, HD, 1,234 viewers]')), 1234)
        self.assertEqual(r.viewers(s(1, 'x 2.5k viewers')), 2500)
        self.assertEqual(r.viewers(s(1, 'plain')), 0)

    def test_claimed_height(self):
        self.assertEqual(r.claimed_height(s(1, '1080p feed')), 1080)
        self.assertEqual(r.claimed_height(s(1, '[HD]')), 720)
        self.assertEqual(r.claimed_height(s(1, '[SD]')), 480)
        self.assertEqual(r.claimed_height(s(1, 'HDR')), 0)

    def test_busy_stream_is_checked_first(self):
        order = r.order_for_check([s('a', 'quiet [HD, 3 viewers]'), s('b', 'busy [SD, 5,000 viewers]')])
        self.assertEqual([x['id'] for x in order], ['b', 'a'])

    def test_long_good_record_beats_one_lucky_play(self):
        rec = {'a': {'ok': 1, 'fail': 0}, 'b': {'ok': 30, 'fail': 1}}
        order = r.order_for_check([s('a'), s('b')], rec)
        self.assertEqual(order[0]['id'], 'b')

    def test_ties_keep_scraper_order(self):
        self.assertEqual([x['id'] for x in r.order_for_check([s(1), s(2), s(3)])], [1, 2, 3])


class Peek(unittest.TestCase):
    def test_master_gives_best_variant(self):
        p = r.peek(MASTER)
        self.assertEqual((p['height'], p['bandwidth'], p['live']), (1080, 4500000, True))

    def test_media_playlist_counts_segments(self):
        p = r.peek(MEDIA)
        self.assertEqual((p['segments'], p['live']), (2, True))
        self.assertFalse(r.peek(MEDIA + '#EXT-X-ENDLIST\n')['live'])

    def test_not_a_playlist(self):
        self.assertIsNone(r.peek('<html>blocked</html>'))
        self.assertEqual(r.judge(None, 1)[0], r.FAILED)

    def test_judge(self):
        self.assertEqual(r.judge(r.peek(MASTER), 1.0), (r.READY, 1080))
        self.assertEqual(r.judge(r.peek(MASTER), 9.0)[0], r.SLOW)
        self.assertEqual(r.judge({'segments': 0, 'height': 0}, 1.0)[0], r.SLOW)


class Rank(unittest.TestCase):
    def test_measured_result_beats_the_guess(self):
        src = [s(1), s(2), s(3)]
        res = {1: {'state': r.READY, 'height': 720, 'seconds': 1}, 2: {'state': r.SLOW, 'height': 1080, 'seconds': 6},
               3: {'state': r.READY, 'height': 1080, 'seconds': 2}}
        ordered, moved = r.rank(src, res)
        self.assertEqual([x['id'] for x in ordered], [3, 1, 2])
        self.assertEqual(moved, {3})   # 1 slid down, only 3 moved up

    def test_unchecked_before_failed_and_ready_first(self):
        src = [s(1), s(2), s(3)]
        res = {1: {'state': r.FAILED}, 3: {'state': r.READY, 'height': 480, 'seconds': 1}}
        self.assertEqual([x['id'] for x in r.rank(src, res)[0]], [3, 2, 1])

    def test_faster_start_breaks_a_picture_tie(self):
        res = {1: {'state': r.READY, 'height': 720, 'seconds': 3}, 2: {'state': r.READY, 'height': 720, 'seconds': 1}}
        self.assertEqual([x['id'] for x in r.rank([s(1), s(2)], res)[0]], [2, 1])


if __name__ == '__main__':
    unittest.main()
