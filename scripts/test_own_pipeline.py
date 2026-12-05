"""own_pipeline (movies, cached torrents): find -> check -> rank -> resolve, on saved fixtures. No site, no Kodi."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import own_pipeline as p  # noqa: E402

GB = 1 << 30


def row(h, quality, gb, seeders, site='a', name='Movie.2020.%s'):
    return {'provider': 'local', 'site': site, 'torrent_hash': h * 40, 'quality': quality, 'size': gb * GB, 'seeders': seeders,
            'name': name % quality, 'magnet': 'magnet:?xt=urn:btih:' + h * 40}


class Service(object):
    def __init__(self, name, cached=None, boom=False):
        self.name, self.label, self._cached, self._boom = name, name.title(), cached, boom

    def make(self):
        outer = self

        class Client(object):
            def cached(self, hashes):
                if outer._boom:
                    raise OSError('down')
                return {h: True for h in hashes if h in outer._cached}
        return type('Api', (), {'client': Client()})() if self._cached is not None else object()


class Rank(unittest.TestCase):
    def test_cached_first_then_resolution_then_size_then_seeders(self):
        a, b, c, d = row('a', '720p', 4, 50), row('b', '1080p', 2, 5), row('c', '1080p', 6, 1), row('d', '4k', 20, 90)
        for item, state in ((a, p.CACHED), (b, p.UNCHECKED), (c, p.UNCHECKED), (d, p.UNCACHED)):
            item['cache'] = state
        self.assertEqual([i['torrent_hash'][0] for i in p.rank([d, c, b, a])], ['a', 'c', 'b', 'd'])

    def test_size_is_read_in_gigabytes_not_bytes(self):
        big, small = row('a', '1080p', 3, 1), row('b', '1080p', 1.5, 9)
        big['cache'] = small['cache'] = p.CACHED
        self.assertEqual(p.rank([small, big])[0]['torrent_hash'][0], 'a')       # ISSUE-624: a bytes value must not look like 3 billion GB

    def test_audio_and_hdr_break_a_tie_before_seeders(self):
        plain, hdr = row('a', '1080p', 3, 99, name='Movie %s'), row('b', '1080p', 3, 1, name='Movie %s HDR Atmos')
        plain['cache'] = hdr['cache'] = p.CACHED
        self.assertEqual(p.rank([plain, hdr])[0]['torrent_hash'][0], 'b')


class Check(unittest.TestCase):
    def test_torbox_marks_cached_and_uncached_in_one_batch(self):
        rows = [row('a', '1080p', 2, 5), row('b', '1080p', 2, 5)]
        p.check(rows, [Service('torbox', cached={'a' * 40})], log=lambda t: None)
        self.assertEqual([r['cache'] for r in rows], [p.CACHED, p.UNCACHED])

    def test_a_service_that_cannot_answer_leaves_rows_unchecked(self):
        rows = [row('a', '1080p', 2, 5)]
        p.check(rows, [Service('debrid')], log=lambda t: None)
        self.assertEqual(rows[0]['cache'], p.UNCHECKED)

    def test_a_failed_check_is_unknown_and_logged_with_the_type_only(self):
        rows, lines = [row('a', '1080p', 2, 5)], []
        p.check(rows, [Service('torbox', cached=set(), boom=True)], log=lines.append)
        self.assertEqual(rows[0]['cache'], p.UNKNOWN)
        self.assertTrue(any('error:OSError' in t for t in lines))

    def test_alldebrid_then_torbox_cached_wins(self):
        rows = [row('a', '1080p', 2, 5)]
        p.check(rows, [Service('debrid'), Service('torbox', cached={'a' * 40})], log=lambda t: None)
        self.assertEqual((rows[0]['cache'], rows[0]['cache_service']), (p.CACHED, 'torbox'))


class Run(unittest.TestCase):
    request = {'media_type': 'movie', 'title': 'Movie', 'year': 2020}

    def search(self, rows, report=None):
        return lambda request, cancel=None, timeout=0: ('ok' if rows else 'empty', list(rows), report or {'a': 'ok'})

    def test_nothing_found(self):
        r = p.run(self.request, self.search([]), [Service('debrid')], 't', lambda *a, **k: 'x', log=lambda t: None)
        self.assertEqual((r.kind, r.why), (p.NONE, 'no_sources'))

    def test_the_cached_row_plays_first(self):
        tried = []

        def res(item, request, token, cancel=None, timeout=0):
            tried.append(item['torrent_hash'][0])
            return 'https://host.example/v.mkv'
        rows = [row('a', '4k', 30, 99), row('b', '1080p', 2, 1)]
        r = p.run(self.request, self.search(rows), [Service('torbox', cached={'b' * 40})], 't', res, log=lambda t: None)
        self.assertEqual((r.kind, tried), (p.PLAY, ['b']))

    def test_a_failed_row_moves_to_the_next_and_three_tries_is_the_limit(self):
        tried = []

        def res(item, request, token, cancel=None, timeout=0):
            tried.append(timeout)
            raise TimeoutError('slow')
        rows = [row(c, '1080p', 2, 9 - i) for i, c in enumerate('abcde')]
        r = p.run(self.request, self.search(rows), [Service('debrid')], 't', res, log=lambda t: None)
        # three quick tries, then one preparing try with the long wait; never a fifth
        self.assertEqual((r.kind, tried), (p.FAILED, [p.UNCHECKED_SECONDS] * 3 + [p.PREPARE_SECONDS]))

    def test_an_uncached_row_is_only_prepared_when_nothing_else_started(self):
        calls, shown = [], []

        def res(item, request, token, cancel=None, timeout=0):
            calls.append(timeout)
            return 'https://host.example/v.mkv'
        rows = [row('a', '1080p', 2, 5)]
        r = p.run(self.request, self.search(rows), [Service('torbox', cached=set())], 't', res, log=lambda t: None, preparing=shown.append)
        self.assertEqual((r.kind, calls, shown), (p.PLAY, [p.PREPARE_SECONDS], [True, False]))

    def test_cached_and_unchecked_rows_are_tried_before_any_preparing(self):
        calls = []

        def res(item, request, token, cancel=None, timeout=0):
            calls.append((item['torrent_hash'][0], timeout))
            if item['torrent_hash'][0] in 'bc':
                raise TimeoutError('slow')
            return 'https://host.example/v.mkv'
        rows = [row('a', '4k', 30, 99), row('b', '1080p', 2, 5), row('c', '720p', 1, 4)]
        r = p.run(self.request, self.search(rows), [Service('torbox', cached={'b' * 40, 'c' * 40})], 't', res, log=lambda t: None)
        self.assertEqual((r.kind, calls), (p.PLAY, [('b', p.CACHED_SECONDS), ('c', p.CACHED_SECONDS), ('a', p.PREPARE_SECONDS)]))

    def test_a_preparing_that_fails_ends_failed_and_clears_the_state(self):
        shown = []

        def res(item, request, token, cancel=None, timeout=0):
            raise TimeoutError('still fetching')
        r = p.run(self.request, self.search([row('a', '1080p', 2, 5)]), [Service('torbox', cached=set())], 't', res, log=lambda t: None, preparing=shown.append)
        self.assertEqual((r.kind, shown), (p.FAILED, [True, False]))

    def test_with_no_service_the_best_row_is_returned_for_a_peer_stream(self):
        rows = [row('a', '720p', 4, 50), row('b', '1080p', 2, 5)]
        r = p.run(self.request, self.search(rows), [], '', lambda *a, **k: 'x', log=lambda t: None)
        self.assertEqual((r.kind, r.item['torrent_hash'][0]), (p.NO_SERVICE, 'b'))

    def test_a_cancel_stops_before_any_try(self):
        r = p.run(self.request, self.search([row('a', '1080p', 2, 5)]), [Service('debrid')], 't', lambda *a, **k: 'x', cancel=lambda: True, log=lambda t: None)
        self.assertEqual(r.kind, p.CANCELED)

    def test_the_log_has_no_link_hash_or_release_name(self):
        lines = []
        rows = [row('a', '1080p', 2, 5, name='Secret.Release.Name.%s')]
        p.run(self.request, self.search(rows), [Service('debrid')], 'TOKEN123', lambda *a, **k: 'https://host.example/p?x=1', log=lines.append)
        text = '\n'.join(lines)
        self.assertTrue(lines and all(t.startswith('Kodi iOS own:') for t in lines))
        for secret in ('Secret', 'Release', 'TOKEN123', 'host.example', 'a' * 40, 'magnet'):
            self.assertNotIn(secret, text)

    def test_one_find_line_per_site(self):
        lines = []
        rows = [row('a', '1080p', 2, 5, site='x')]
        p.find(self.request, self.search(rows, {'x': 'ok', 'y': 'empty', 'z': 'timeout'}), log=lines.append)
        self.assertEqual([t for t in lines if 'find site=' in t],
                         ['Kodi iOS own: find site=x found=1', 'Kodi iOS own: find site=y outcome=empty', 'Kodi iOS own: find site=z outcome=timeout'])


class Resume(unittest.TestCase):
    def test_resume_offset_ignores_the_start_and_the_end(self):
        self.assertEqual(p.resume_offset({'position': 1500, 'total': 6000}), 1500)
        self.assertEqual(p.resume_offset({'position': 30, 'total': 6000}), 0)
        self.assertEqual(p.resume_offset({'position': 5900, 'total': 6000}), 0)
        self.assertEqual(p.resume_offset({}), 0)
        self.assertEqual(p.resume_offset(None), 0)


class Entry(unittest.TestCase):
    def test_request_from_the_plugin_url(self):
        r = p.request_from_params({'type': 'movie', 'title': 'Inception', 'year': '2010', 'tmdb': '27205', 'imdb': 'tt1375666'})
        self.assertEqual((r['media_type'], r['title'], r['year'], r['purpose'], r['integrated_stream']), ('movie', 'Inception', 2010, 'stream', True))

    def test_tv_and_unidentified_titles_are_not_taken_yet(self):
        self.assertIsNone(p.request_from_params({'type': 'episode', 'title': 'Show', 'tmdb': '1', 'season': '1', 'episode': '2'}))
        self.assertIsNone(p.request_from_params({'type': 'movie', 'title': ''}))

    def test_the_player_file_points_at_the_watch_plugin_and_the_bootstrap_manifest_is_unchanged(self):
        base = ROOT / 'migration/bundled-bootstrap'
        player = json.loads((base / 'resources/players/ios.own.json').read_text())
        self.assertEqual(player['plugin'], 'plugin.video.kodi.ios.watch')
        self.assertIn('plugin://plugin.video.kodi.ios.watch/?action=own_play&type=movie', player['play_movie'])
        self.assertNotIn('play_episode', player)
        # A pluginsource here would take over RunScript(service.kodi.ios.bootstrap, ...) and Addons.ExecuteAddon (seen on the rig): never add one.
        self.assertNotIn('pluginsource', (base / 'addon.xml').read_text())
        self.assertIn("action')=='own_play'", (ROOT / 'migration/import-overlays/plugin.video.kodi.ios.watch/default.py').read_text())


if __name__ == '__main__':
    unittest.main()
