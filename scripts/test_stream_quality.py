"""stream_quality (DEC-096): the four cards, their tags and lines, the window properties, the switches, the season memory, the banner and the own_play chooser. No Kodi."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import own_pipeline as p  # noqa: E402
import stream_quality as q  # noqa: E402

GB = 1 << 30


def row(h, quality, gb, cache=p.CACHED):
    return {'provider': 'local', 'torrent_hash': h * 40, 'quality': quality, 'size': gb * GB, 'seeders': 5, 'name': 'Movie.2020.%s' % quality, 'site': 'a', 'cache': cache}


def ranked(rows, fit=None):
    return p.rank(rows, fit=fit)


class Cards(unittest.TestCase):
    def test_four_cards_in_order_with_best_fit_on_what_best_match_plays(self):
        cards = q.model(ranked([row('a', '1080p', 4.4), row('b', '720p', 1.9), row('c', '4k', 21)]))
        self.assertEqual([c['label'] for c in cards], ['4K', '1080p', '720p', 'SD'])
        self.assertEqual([c['found'] for c in cards], [True, True, True, False])
        self.assertEqual([c['tag'] for c in cards], ['BEST FIT', '', '', ''])      # nothing known about the connection: the highest quality is what Best match plays
        self.assertEqual(cards[1]['size'], '4.4 GB')
        cards = q.model(ranked([row('a', '1080p', 4.4), row('b', '720p', 1.9)]))
        self.assertEqual(([c['tag'] for c in cards], cards[0]['found'], cards[1]['line']), (['', 'BEST FIT', '', ''], False, 'Good fit'))

    def test_a_quality_too_heavy_for_the_connection_may_buffer(self):
        fit = p.make_fit({'media_type': 'movie'}, limit=10.0)
        cards = q.model(ranked([row('a', '1080p', 4.4), row('c', '4k', 30)], fit), fit)
        self.assertEqual((cards[0]['tag'], cards[0]['kind'], cards[0]['line']), ('MAY BUFFER', 'warn', 'Fast connection'))
        self.assertEqual(cards[1]['tag'], 'BEST FIT')

    def test_lighter_and_smallest_lines(self):
        cards = q.model(ranked([row('a', '1080p', 4.4), row('b', '720p', 1.9), row('c', 'sd', .7)]))
        self.assertEqual((cards[2]['line'], cards[3]['line']), ('Lighter', 'Smallest'))

    def test_nothing_found_stays_in_place_and_says_so(self):
        out = q.props(q.model(ranked([row('a', '1080p', 4.4)])), 'Wolf Hall', 'Movie · 2015')
        self.assertEqual((out['q.1.off'], out['q.1.size'], out['q.1.line']), ('1', 'Not found', 'Nothing for this film'))
        self.assertEqual(out['q.2.off'], '')

    def test_no_source_names_anywhere_in_the_properties(self):
        rows = [row('a', '1080p', 4.4)]
        rows[0]['site'] = 'apibay'
        rows[0]['name'] = 'Release.Group.Name.1080p'
        text = ' '.join(q.props(q.model(ranked(rows)), 'T', 'S').values()).lower()
        self.assertNotIn('apibay', text)
        self.assertNotIn('release', text)


class Props(unittest.TestCase):
    def test_a_tapped_card_lights_up_and_the_note_says_what_happens(self):
        out = q.props(q.model(ranked([row('a', '1080p', 4.4)])), 'The Bear', 'S02 · E03', tapped='1080p')
        self.assertEqual((out['q.2.on'], out['busy'], out['note']), ('1', '1', 'Finding the best 1080p source…'))
        self.assertEqual(out['q.1.on'], '')

    def test_sub_lines(self):
        self.assertEqual(q.sub_line({'type': 'episode', 'season': '2', 'episode': '3'}), 'S02 · E03')
        self.assertEqual(q.sub_line({'type': 'movie', 'year': '1995'}), 'Movie · 1995')
        self.assertEqual(q.sub_line({'type': 'movie', 'year': '1995'}, runtime=170 * 60), 'Movie · 1995 · 2 h 50 min')


class Memory(unittest.TestCase):
    ep = {'type': 'episode', 'tmdb': '136315', 'season': '2', 'episode': '3'}

    def test_a_season_remembers_and_another_season_does_not(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(q.remember(d, self.ep, '1080p'))
            self.assertEqual(q.recall(d, dict(self.ep, episode='4')), '1080p')
            self.assertEqual(q.recall(d, dict(self.ep, season='3')), '')

    def test_a_film_is_never_remembered(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(q.remember(d, {'type': 'movie', 'tmdb': '949'}, '1080p'))
            self.assertEqual(q.recall(d, {'type': 'movie', 'tmdb': '949'}), '')

    def test_the_file_stays_small(self):
        with tempfile.TemporaryDirectory() as d:
            for n in range(q.KEEP_MAX + 30):
                q.remember(d, dict(self.ep, tmdb=str(n)), '720p', now=n)
            self.assertEqual(len(q._load(d)), q.KEEP_MAX)

    def test_switches(self):
        on = lambda cond: cond == 'Skin.HasSetting(%s)' % q.AUTO
        self.assertTrue(q.auto_on(on))
        self.assertTrue(q.keep_on(on))
        self.assertFalse(q.keep_on(lambda cond: cond == 'Skin.HasSetting(%s)' % q.NO_KEEP))
        self.assertFalse(q.auto_on(lambda cond: False))


class Banner(unittest.TestCase):
    def test_words(self):
        self.assertEqual(q.banner('1080p', '', 'auto'), 'Playing in 1080p')
        self.assertEqual(q.banner('1080p', '1080p', 'kept'), 'Playing in 1080p, like the last episode')
        self.assertEqual(q.banner('720p', '1080p', 'picked'), "Couldn't start 1080p. Playing in 720p")
        self.assertEqual(q.banner('1080p', '1080p', 'picked'), '')


class Chooser(unittest.TestCase):
    values = {'type': 'episode', 'tmdb': '1', 'season': '1', 'episode': '2', 'title': 'Show'}

    class FakeSheet(object):
        shown = []

        def __init__(self, cards, title, sub, poster=''):
            self.cards, self.title, self.sub, self.closed = cards, title, sub, False
            Chooser.FakeSheet.shown.append(self)

        def ask(self):
            return '720p'

        def close(self):
            self.closed = True

    def make(self, auto=False, no_keep=False, remembered=''):
        import own_play
        import unittest.mock as mock
        flags = {q.AUTO: auto, q.NO_KEEP: no_keep}
        visible = lambda cond: flags.get(cond[len('Skin.HasSetting('):-1], False)
        self.FakeSheet.shown = []
        with tempfile.TemporaryDirectory() as d:
            if remembered:
                q.remember(d, self.values, remembered)
            with mock.patch.object(own_play, 'profile_dir', lambda: d), mock.patch.object(own_play, 'poster_of', lambda v: ''):
                return own_play.make_chooser(self.values, None, {}, sheet_factory=self.FakeSheet, visible=visible)

    def test_auto_select_asks_nothing(self):
        choose, _, state = self.make(auto=True)
        self.assertIsNone(choose)
        self.assertEqual((self.FakeSheet.shown, state['how']), ([], 'auto'))

    def test_the_sheet_opens_and_its_answer_is_the_quality(self):
        choose, closer, state = self.make()
        self.assertEqual(choose(ranked([row('a', '1080p', 4), row('b', '720p', 1)])), '720p')
        self.assertEqual((len(self.FakeSheet.shown), state['how']), (1, 'picked'))
        closer()
        self.assertTrue(self.FakeSheet.shown[0].closed)

    def test_a_remembered_season_quality_plays_without_a_sheet(self):
        choose, _, state = self.make(remembered='1080p')
        self.assertEqual(choose(ranked([row('a', '1080p', 4), row('b', '720p', 1)])), '1080p')
        self.assertEqual((self.FakeSheet.shown, state['how']), ([], 'kept'))

    def test_a_remembered_quality_that_is_missing_plays_best_match(self):
        choose, _, _ = self.make(remembered='4k')
        self.assertIsNone(choose(ranked([row('a', '1080p', 4)])))

    def test_switching_the_season_memory_off_asks_every_episode(self):
        choose, _, state = self.make(no_keep=True, remembered='1080p')
        choose(ranked([row('a', '1080p', 4)]))
        self.assertEqual((len(self.FakeSheet.shown), state['how']), (1, 'picked'))


class Window(unittest.TestCase):
    def test_the_window_has_four_cards_a_switch_and_cancel(self):
        import pages
        import portrait
        import re
        xml = pages.stream_quality_sheet(portrait)
        for control in (9801, 9802, 9803, 9804, 9810, 9811):
            self.assertIn('id="%d"' % control, xml)
        self.assertIn('Always pick for me', xml)
        self.assertNotRegex(xml, r'(?i)apibay|torrentio|release')
        self.assertTrue(re.search(r'IOSStreamQuality', (ROOT / 'migration/bundled-bootstrap/resources/lib/pages.py').read_text()))


class PosterOf(unittest.TestCase):
    """Build 1051 (owner screenshot): the quality sheet showed a grey square, because it read a property only the Season sheet sets."""
    def test_the_poster_is_the_titles_own(self):
        import own_play
        self.assertEqual(own_play.poster_of({}, {'tvshow.poster': 'show.jpg', 'tvshow.fanart': 'f.jpg'}), 'show.jpg')
        self.assertEqual(own_play.poster_of({}, {'poster': 'film.jpg'}), 'film.jpg')
        self.assertEqual(own_play.poster_of({}, {}), '')


if __name__ == '__main__':
    unittest.main()
