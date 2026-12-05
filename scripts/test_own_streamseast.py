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
