"""Telling the owner up front that a link is too slow to cast (owner, 2026-12-05)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import cast_preflight as cp  # noqa: E402

MB = 1048576
HOUR = 7200


def probe(got, seconds, total):
    return lambda url: (got, seconds, total)


class Preflight(unittest.TestCase):
    def test_the_owners_4k_film_is_too_slow(self):   # 20 GB in 2 h needs about 2.8 MB/s; the link gave 0.5 MB/s
        r = cp.check('http://x/a.mkv', HOUR, probe(int(2 * MB), 4.0, 20 * 1024 * MB))
        self.assertTrue(r['slow'])
        self.assertIn('too slow to cast', cp.words(r))
        self.assertIn('0.5 MB/s', cp.words(r))
        self.assertIn('1080p', cp.words(r))

    def test_the_owners_debrid_link_at_1_1_to_1_5_mb_per_s_for_a_1_3_mb_per_s_film_is_told_at_once(self):   # ISSUE-765
        for rate in (1.1, 1.4, 1.5):
            r = cp.check('http://x/a.mkv', 6200, probe(int(rate * 3 * MB), 3.0, int(7.9 * 1024 * MB)))
            self.assertTrue(r['slow'], rate)

    def test_a_fast_link_passes(self):
        r = cp.check('http://x/a.mkv', HOUR, probe(6 * MB, 1.0, 20 * 1024 * MB))   # 6 MB/s for a 2.8 MB/s film: 1.5 times and more
        self.assertFalse(r['slow'])

    def test_a_stalled_link_is_slow_whatever_it_needs(self):
        self.assertTrue(cp.check('http://x/a.mkv', HOUR, probe(1000, 4.0, 20 * 1024 * MB))['slow'])

    def test_small_films_are_not_measured(self):      # 1.7 GB in 45 min is about 0.6 MB/s
        self.assertIsNone(cp.check('http://x/a.mkv', 2700, probe(10, 4.0, int(1.7 * 1024 * MB))))

    def test_unknown_size_or_duration_is_not_judged(self):
        self.assertIsNone(cp.check('http://x/a.mkv', HOUR, probe(MB, 1.0, 0)))
        self.assertIsNone(cp.check('http://x/a.mkv', 0, probe(MB, 1.0, 10 * 1024 * MB)))
        self.assertIsNone(cp.check('http://x/a.mkv', 'n/a', probe(MB, 1.0, 10 * 1024 * MB)))
        self.assertIsNone(cp.check('', HOUR, probe(MB, 1.0, 10 * 1024 * MB)))


class Wired(unittest.TestCase):
    def test_the_card_and_the_flow_use_it(self):
        import airplay_flow
        props = airplay_flow.problem_view('too_slow', 'Film', reason='x')
        self.assertEqual((props['b1.action'], props['link.action']), ('go', 'watch'))
        self.assertIn('go', airplay_flow.GLYPHS)
        src = (ROOT / 'migration/bundled-bootstrap/cast.py').read_text()
        self.assertIn('cast_preflight.check(source,duration)', src)
        self.assertIn("problem_view('too_slow'", src)
        self.assertIn("if action!='go':", src)


if __name__ == '__main__':
    unittest.main()
