"""StreamsEast extractor (streamseast.ws): listing with start times and ESPN ids, isLive gate, packed player script, direct HLS; plus the ESPN-id match in pick()."""
import calendar
import sys
import time
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
import own_sources as o  # noqa: E402

NOW = 1_800_000_000
PL = '#EXTM3U\n#EXT-X-VERSION:3\n#EXTINF:2,\ns.ts\n'
ALPHABET, BASE, OFFSET = 'xyzabcdefg', 9, 7


def pack(text):
    """The inverse of own_sources.unpack: what the site's eval(function(h,u,n,t,e,r)...) carries."""
    groups = []
    for ch in text:
        value, digits = ord(ch) + OFFSET, ''
        while value:
            digits = ALPHABET[value % BASE] + digits
            value //= BASE
        groups.append(digits or ALPHABET[0])
    cipher = ALPHABET[BASE].join(groups) + ALPHABET[BASE]
    return 'eval(function(h,u,n,t,e,r){r="";return r}("%s",1,"%s",%d,%d,1))' % (cipher, ALPHABET, OFFSET, BASE)


def when(t):
    return time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(t))


def listing(start):
    return ('<a href="/soccer/401879213/chelsea-vs-liverpool" class="matches" aria-label="Chelsea vs Liverpool - English Premier League">'
            '<div><script>date = moment(\'%s\').calendar(moment());</script></div></a>'
            '<a href="/soccer/401879999/a-vs-b" class="matches" aria-label="A vs B - Other">no time here</a>') % when(start)


def site(live='in', playlist=PL, stream='https://cdn.example/x/live.m3u8'):
    def fetch(url, headers=None, timeout=None):
        if url.endswith('/soccer'):
            return 'https://streamseast.dad/soccer', listing(NOW - 1800)
        if '/soccer/4018792' in url:
            return url, '<script>let isLive = "%s";</script><iframe src="https://streamseast.fit/soccer/liverpool.html"></iframe>' % live
        if url.startswith('https://streamseast.fit/'):
            return url, '<html>%s</html>' % pack('player.src({ src: "%s", type: "x" });' % stream)
        if url == stream:
            return url, playlist
        raise OSError('unexpected ' + url)
    return fetch


GAME = {'id': 'espn:EPL:401879213', 'league': 'EPL', 'sport': 'Soccer', 'state': 'live', 'start': NOW - 1800, 'away': {'name': 'Liverpool'}, 'home': {'name': 'Chelsea'}}


class StreamsEast(unittest.TestCase):
    def setUp(self):
        o.BREAKER.state.clear()

    def test_unpack_roundtrip_and_garbage(self):
        self.assertEqual(o.unpack(pack('hello "world" ü')), 'hello "world" ü')
        self.assertEqual(o.unpack('<html>no packer</html>'), '')
        self.assertEqual(o.unpack('eval(function(h,u,n,t,e,r){}("zzz",1,"ab",0,5,1))'), '')

    def test_listing_has_start_espn_id_and_league(self):
        events = o.StreamsEast().events(site(), ['soccer'])
        self.assertEqual(events[0]['espn'], '401879213')
        self.assertEqual(events[0]['start'], NOW - 1800)
        self.assertEqual(events[0]['league'], 'English Premier League')
        self.assertTrue(events[1]['live_only'] and events[1]['start'] is None)

    def test_live_game_gives_a_direct_verified_stream(self):
        notes = []
        found = o.find(GAME, site(), [o.StreamsEast], now=NOW, note=notes.append)
        self.assertEqual(len(found), 1)
        self.assertIn('cdn.example', found[0]['play'])
        self.assertIn('"embed":""', found[0]['play'])       # plain HLS: no proxy
        self.assertEqual(found[0]['addon'], 'Own')

    def test_not_live_yet_and_not_a_playlist_give_nothing(self):
        self.assertEqual(o.find(GAME, site(live='pre'), [o.StreamsEast], now=NOW), [])
        self.assertEqual(o.find(GAME, site(playlist='<html>no</html>'), [o.StreamsEast], now=NOW), [])

    def test_espn_id_matches_even_when_names_and_league_differ(self):
        odd = dict(GAME, away={'name': 'Zzz'}, home={'name': 'Qqq'}, league='OTHER')
        events = [{'title': 'Chelsea vs Liverpool', 'league': 'x', 'start': None, 'espn': '401879213', 'ref': 'r'}]
        self.assertEqual(len(o.pick(odd, events, NOW)), 1)
        self.assertEqual(o.pick(dict(odd, id='espn:EPL:1'), events, NOW), [])

    def test_a_game_asks_only_its_own_sport_page(self):
        asked = []

        def fetch(url, headers=None, timeout=None):
            asked.append(url)
            return url, ''
        o.StreamsEast().events_for(dict(GAME, league='NBA'), fetch)
        self.assertEqual(asked, ['https://streamseast.ws/nba'])
        asked.clear()
        o.StreamsEast().events_for(dict(GAME, league='XYZ', sport='Tennis'), fetch)
        self.assertEqual(asked, [])

    def test_is_in_the_default_set_and_off_by_default(self):
        self.assertIn(o.StreamsEast, o.EXTRACTORS)
        self.assertFalse(o.enabled({}))


class MoreSites(unittest.TestCase):
    def setUp(self):
        o.BREAKER.state.clear()
        o._DOMAINS[0] = None

    def test_streameast_cool_live_pill_embed_and_base64_playlist(self):
        import base64
        playlist = base64.b64encode(b'https://cdn.example/p/index.m3u8').decode()
        home = ('<li class="f1-podium--item match-card"><a href="https://streameast.cool/nba/a-b/1" class="f1-podium--link"><span class="f1-podium--rank">NBA </span>'
                '<span class="f1-podium--driver f1--xs"><span>Boston Celtics vs Miami Heat</span></span><span class="card-live-pill">LIVE</span></a></li>'
                '<li class="f1-podium--item"><a href="https://streameast.cool/nba/c-d/2"><span class="f1-podium--driver"><span>C vs D</span></span><span>4 hours from now</span></a></li>')

        def fetch(url, headers=None, timeout=None):
            if url == 'https://streameast.cool/':
                return url, home
            if url.endswith('/nba/a-b/1'):
                return url, '<iframe src="https://gooz.example/embed/9"></iframe>'
            if 'gooz.example' in url:
                return url, "var player = new Clappr.Player({ source: window.atob('%s') })" % playlist
            if url.endswith('index.m3u8'):
                return url, PL
            raise OSError(url)
        events = o.StreamEastCool().events(fetch)
        self.assertEqual([e['title'] for e in events], ['Boston Celtics vs Miami Heat'])      # only the one with the LIVE pill
        game = {'id': 'espn:NBA:1', 'league': 'NBA', 'state': 'live', 'start': NOW - 600, 'away': {'name': 'Miami Heat'}, 'home': {'name': 'Boston Celtics'}}
        found = o.find(game, fetch, [o.StreamEastCool], now=NOW)
        self.assertEqual(len(found), 1)
        self.assertIn('cdn.example', found[0]['play'])

    def test_ondemand_json_listing_signed_playlist_and_viewers(self):
        import json
        api = {'success': True, 'streams': [{'category': 'football', 'streams': [
            {'id': 'tsdb-1', 'name': 'x', 'league': 'EPL', 'starts_at': NOW - 600, 'status': 'live', 'viewers': 345,
             'teams': {'home': {'name': 'Chelsea'}, 'away': {'name': 'Liverpool'}}},
            {'id': 'ch-24', 'name': 'A 24/7 channel', 'always_live': 1, 'starts_at': 0, 'teams': {}}]}]}

        def fetch(url, headers=None, timeout=None):
            if url.endswith('/papi/api/streams'):
                return url, json.dumps(api)
            if url.endswith('/papi/extract-url/tsdb-1'):
                return url, json.dumps({'success': True, 'hlsUrl': 'https://cdn.example/live/playlist.m3u8?tk=abc&e=1'})
            if 'playlist.m3u8' in url:
                return url, PL
            raise OSError(url)
        events = o.OnDemand().events(fetch)
        self.assertEqual([e['ref'] for e in events], ['tsdb-1'])                 # the 24/7 channel is not an event
        found = o.find(GAME, fetch, [o.OnDemand], now=NOW)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['viewers'], 345)
        self.assertIn('tk%3Dabc', found[0]['play'].replace('=', '%3D') if 'tk=abc' in found[0]['play'] else found[0]['play'])

    def test_extractors_follow_the_resolved_address(self):
        import own_domains
        pages = {'streamseast.dad': ('streamseast.dad', '<a href="/soccer/1/a-vs-b" aria-label="A vs B - L">x</a>' + 'x' * 2500)}

        def fetch(url, headers=None, timeout=None):
            host = own_domains.host_of(url)
            if host in pages:
                return 'https://%s/' % host, pages[host][1]
            raise OSError('down')
        o._DOMAINS[0] = own_domains.Domains(fetch)
        try:
            ext = o.StreamsEast()
            ext.events(fetch, ['soccer'])
            self.assertEqual(ext.BASE, 'https://streamseast.dad')                  # .ws is gone; the resolver found the new ending
        finally:
            o._DOMAINS[0] = None

    def test_all_ported_sites_are_in_the_default_set(self):
        for cls in (o.StreamsCenter, o.FawaNews, o.TopSurge, o.StreamsEast, o.StreamEastCool, o.OnDemand):
            self.assertIn(cls, o.EXTRACTORS)


class Checker(unittest.TestCase):
    def test_table_and_live_window(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import own_sources_check as c
        self.assertTrue(c.looks_live({'start': NOW - 600}, NOW))
        self.assertFalse(c.looks_live({'start': NOW - 4 * 3600}, NOW))
        self.assertFalse(c.looks_live({'start': NOW + 3600}, NOW))
        self.assertTrue(c.looks_live({'start': None, 'live_only': True}, NOW))
        site = {'site': 'X', 'key': 'x', 'listed': 5, 'live_looking': 2, 'resolved': 1, 'playable': 1, 'note': '',
                'channels': [{'resolved': True, 'playlist_ok': True, 'bytes': 9, 'kbps': 800, 'height': 720, 'first': 1.5, 'proxy': False, 'host': 'h', 'why': '', 'ok': True}]}
        text = c.table([site], [{'name': 'dead.example', 'result': 'HTTP 302'}], 'sandbox network', '2026-12-05')
        self.assertIn('| X | 5 | 2 | 1 | 1 | 800 | 1.5 | no | - |', text)
        self.assertIn('dead.example', text)
        self.assertTrue(text.startswith(c.BEGIN) and text.endswith(c.END))
        self.assertEqual(c.median([0, 10, 30]), 20)


if __name__ == '__main__':
    unittest.main()
