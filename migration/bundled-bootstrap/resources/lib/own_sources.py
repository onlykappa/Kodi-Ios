"""Our own sports sources (DEC-088, owner 2026-12-05): ask a few sports sites ourselves for the streams of ONE game, no add-on in between.

Free of Kodi, and free of any network code of its own: every request goes through an injected `fetch(url, headers=None) -> (final_url, text)`, so the host tests
run on hand-written fixtures. OFF by default (see enabled()); nothing in the live Sports provider calls this yet.

Flow for one ESPN game: each extractor lists its events, the one event that is THIS game is picked (same league, same two teams, start within
sports_merge.SAME_GAME_WITHIN, game not stale; two different matches are never guessed between), its streams are resolved to plain HLS addresses that
answered with a playlist, and they come back as source dicts of the shape the game page already knows (id, addon, quality, language, play, also) plus
`viewers` where the site says so. The site's name never reaches a source's visible fields: addon is the neutral "Own", and the page shows "Source N" anyway.

`play` is {"e": "OwnSources", "l": {"address": "<hls>|Referer=..&Origin=..&User-Agent=.."}}: not a Crew or Loop route, so sports_source_probe.checkable() is true and
the page may look at it before Play. LIVE BEHAVIOUR IS UNPROVEN: see docs/SCRAPERS.md.
"""
import hashlib
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, wait
from urllib.parse import urlencode, urljoin, urlsplit, quote

import sports_independent as si
import sports_jet
import sports_match
import sports_merge
import sports_source_rank

NAME = 'OwnSources'
ADDON = 'Own'
ENV = 'KODIIOS_OWN_SOURCES'
SETTING = 'own_sources'
TIMEOUT = 12          # seconds one extractor may take in all (listing plus resolving)
STEP = 6              # seconds one request may take
MAX_SOURCES = 8
PER_EXTRACTOR = 5     # streams resolved per extractor
TWIN = 120            # two listings of one game whose starts differ by less than this are one listing seen twice
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile Safari/604.1'
_M3U8 = re.compile(r'''https?:(?:\\?/){2}[^\s"'<>]+?\.m3u8(?:\?[^\s"'<>\\]*)?''', re.I)
_IFRAME = re.compile(r'<iframe\b[^>]*\bsrc\s*=\s*["\']([^"\']+)', re.I)
_BAD_IFRAME = ('getbanner', 'ad.html', 'doubleclick', 'googlesyndication')


def enabled(env=None, setting=None):
    """False unless the env switch KODIIOS_OWN_SOURCES or the setting `own_sources` (a callable returning its text) says 1/true/on/yes."""
    env = os.environ if env is None else env
    for value in (env.get(ENV), setting(SETTING) if callable(setting) else None):
        if str(value or '').strip().lower() in ('1', 'true', 'on', 'yes'):
            return True
    return False


def host_of(url):
    return (urlsplit(str(url or '')).hostname or '').lower()


def with_headers(address, referer):
    """Kodi's 'address|Header=value&...' form (what sports_source_probe.split_address reads)."""
    parts = urlsplit(referer or address)
    origin = '%s://%s' % (parts.scheme, parts.netloc) if parts.scheme and parts.netloc else ''
    headers = {'User-Agent': UA}
    if referer:
        headers['Referer'] = referer
    if origin:
        headers['Origin'] = origin
    return address + '|' + urlencode(headers, quote_via=quote)


def hls_in(text, base):
    """First .m3u8 address written in a page (also JSON-escaped), made absolute; '' when none."""
    found = _M3U8.search(text or '')
    if not found:
        return ''
    return urljoin(base, found.group(0).replace('\\/', '/').replace('\\u0026', '&'))


def is_playlist(text):
    return str(text or '').lstrip().startswith('#EXTM3U')


def walk(fetch, url, referer, hops=5):
    """Follow an embed page chain (iframe after iframe) to a playlist that really answered as one. -> (hls address, referer it needs, the playlist body) or None.
    The body is the answer that proved it: a verified source carries it, so nothing refetches it (an edge grant answers only its first 1-3 requests).
    Written from reading the embed chain of the StreamsCenter and Streamed scrapers; only plain pages, no helper that decodes anything."""
    for _ in range(hops):
        try:
            final, body = fetch(url, {'Referer': referer})
        except Exception:
            return None
        if is_playlist(body):
            return final, referer, body
        grant = re.search(r'https?://[^\s"\']+?/sh/access/[^\s"\']+?\.json', body or '')       # an edge grant: the same path ending .m3u8 is the playlist
        address = (grant.group(0).rsplit('.', 1)[0] + '.m3u8') if grant else hls_in(body, final)
        if address:
            try:
                playlist_url, playlist = fetch(address, {'Referer': final})
            except Exception:
                return None
            return (playlist_url, final, playlist) if is_playlist(playlist) else None
        frames = [urljoin(final, f.replace('&amp;', '&')) for f in _IFRAME.findall(body or '') if not any(b in f.lower() for b in _BAD_IFRAME)]
        if not frames:
            return None
        url, referer = frames[0], final
    return None


class StreamsCenter:
    """streamcenter.st: listing /game-cards/embed, a game's /watch page names its embed sources, each resolves through an embed chain. No viewer counts."""
    key = 'a'

    def events(self, fetch):
        items = si.StreamsCenter(get=lambda url: fetch(url, {'Referer': si.BASE + '/'})).get_items()
        return [{'title': i.title, 'league': i.league, 'start': sports_jet.epoch_of(i.starttime), 'ref': i.links[0].address} for i in items if i.links]

    def streams(self, event, fetch):
        address = event['ref']
        if not address.startswith(si.BASE + '/watch/'):
            return []
        game_id = address.rsplit('/', 1)[-1]
        _, page = fetch(address, {'Referer': si.BASE + '/'})
        out = []
        for source_id, provider in dict.fromkeys(si.source_entries(page)):
            api = si.BASE + '/api/stream-link/%s/%s/%s' % (quote(provider, safe=''), quote(game_id, safe=''), quote(source_id, safe=''))
            found = walk(fetch, api, address)
            if found:
                out.append({'address': found[0], 'referer': found[1], 'body': found[2], 'embed': api, 'embed_referer': address, 'viewers': 0, 'quality': '', 'language': ''})
            if len(out) >= PER_EXTRACTOR:
                break
        return out


class Streamed:
    """streamed.pk: JSON API. /api/matches/all-today/popular lists matches (id, title, category, date in ms, sources [{source, id}]); /api/stream/<source>/<id> lists
    its streams (streamNo, language, hd, viewers, embedUrl). Embeds on the hosts below need a decoding helper this layer does not have yet: they are skipped, not guessed."""
    key = 'b'
    BASE = 'https://streamed.pk'
    NEEDS_HELPER = ('embed.st', 'embedsports.top', 'pooembed', 'embedindia')

    def _json(self, fetch, path):
        _, text = fetch(self.BASE + path, {'Referer': self.BASE + '/', 'Accept': 'application/json'})
        return json.loads(text)

    def events(self, fetch):
        try:
            sports = {s['id']: s['name'] for s in self._json(fetch, '/api/sports')}
        except Exception:
            sports = {}
        out = []
        for m in self._json(fetch, '/api/matches/all-today/popular'):
            try:
                date = int(m.get('date') or 0)
                out.append({'title': str(m['title']), 'league': sports.get(m.get('category'), str(m.get('category') or '')), 'start': date // 1000 if date else None,
                            'ref': [(s['source'], s['id']) for s in m.get('sources') or [] if s.get('source') and s.get('id')]})
            except (KeyError, TypeError, ValueError):
                continue
        return out

    def streams(self, event, fetch):
        listed = []
        for source, source_id in event['ref'][:3]:
            try:
                listed.extend(x for x in self._json(fetch, '/api/stream/%s/%s' % (quote(str(source), safe=''), quote(str(source_id), safe=''))) if isinstance(x, dict) and x.get('embedUrl'))
            except Exception:
                continue
        listed.sort(key=lambda x: -int(x.get('viewers') or 0))
        out = []
        for entry in listed:
            embed = str(entry['embedUrl'])
            if any(h in embed for h in self.NEEDS_HELPER):
                continue
            found = walk(fetch, embed, self.BASE + '/')
            if found:
                out.append({'address': found[0], 'referer': found[1], 'body': found[2], 'embed': embed, 'embed_referer': self.BASE + '/', 'viewers': int(entry.get('viewers') or 0), 'quality': '720p' if entry.get('hd') else '',
                            'language': sports_jet.language_of(entry.get('language') or '')})
            if len(out) >= PER_EXTRACTOR:
                break
        return out


EXTRACTORS = (StreamsCenter, Streamed)


def pick(game, events, now=None):
    """The ONE event that is this game, or None. Same league, same two teams (either order: sites differ on who is listed first), start within
    sports_merge.SAME_GAME_WITHIN; an event with no start is never matched. Several different matches (a doubleheader, a lookalike) -> None, never closest-wins;
    one match listed twice (starts under TWIN apart) -> the first. Returns the matching events."""
    if sports_match.status(game, now) == 'stale':
        return []
    found = []
    for event in events:
        pair = sports_jet.teams(event.get('title'))
        start = event.get('start')
        if not pair or not start or sports_jet.league_of(event.get('league'), event.get('title'))[0] != game.get('league'):
            continue
        away, home = {'name': pair[0]}, {'name': pair[1]}
        for a, h in ((away, home), (home, away)):
            if sports_merge.same_game(game, {'league': game.get('league'), 'start': start, 'away': a, 'home': h}):
                found.append(event)
                break
    if len(found) > 1 and any(abs(e['start'] - found[0]['start']) >= TWIN for e in found[1:]):
        return []
    return found


def one_extractor(extractor, game, fetch, now, note):
    """Sources of one extractor for the game: [] on no match, ambiguity or any failure (a failure is a note, never an exception)."""
    try:
        events = pick(game, extractor.events(fetch), now)
        if not events:
            note('%s: no match' % extractor.key)
            return []
        out, seen = [], set()
        for event in events:
            for s in extractor.streams(event, fetch):
                if s['address'] not in seen:
                    seen.add(s['address'])
                    out.append(s)
        note('%s: %d streams' % (extractor.key, len(out)))
        return out
    except Exception as error:
        note('%s: failed (%s)' % (extractor.key, type(error).__name__))
        return []


def source_of(game, stream, key, n):
    # `embed` + `embed_referer` are what own_proxy re-walks for a fresh grant on every playlist refresh; `address` is only the address this walk found (its grant is single-use).
    play = {'e': NAME, 'l': {'address': with_headers(stream['address'], stream.get('referer')), 'embed': stream.get('embed') or '', 'embed_referer': stream.get('embed_referer') or ''}}
    ident = 'own-' + hashlib.sha1(('%s|%s|%s' % (game.get('id'), key, stream['address'].split('?')[0])).encode()).hexdigest()[:10]
    return {'id': ident, 'addon': ADDON, 'quality': stream.get('quality') or '', 'language': stream.get('language') or '', 'tag': '', 'also': [], 'alts': [],
            'viewers': int(stream.get('viewers') or 0), 'play': json.dumps(play, separators=(',', ':'))}


def find(game, fetch, extractors=None, timeout=TIMEOUT, now=None, note=lambda text: None, step=STEP, proxy=None):
    """Source dicts for one ESPN game, most promising first. Never raises; [] when nothing matched. `fetch(url, headers=None, timeout=None)` is injected.
    Extractors run in parallel; one that is not done after `timeout` seconds is left behind and counted as failed."""
    now = time.time() if now is None else now
    extractors = [e() if isinstance(e, type) else e for e in (EXTRACTORS if extractors is None else extractors)]

    def bound(url, headers=None, _fetch=fetch):
        return _fetch(url, headers, step)

    pool = ThreadPoolExecutor(max_workers=max(1, len(extractors)))
    try:
        futures = {pool.submit(one_extractor, e, game, bound, now, note): e for e in extractors}
        done, late = wait(futures, timeout=timeout)
        for f in late:
            note('%s: timed out' % futures[f].key)
        sources = []
        for e in extractors:
            f = next(f for f, x in futures.items() if x is e)
            if f in done:
                for s in f.result():
                    if proxy is not None and s.get('body') and s.get('embed'):     # the first playlist body is handed on, not fetched again
                        proxy.seed(s['embed'], s['embed_referer'], s['address'], s['body'])
                    sources.append(source_of(game, s, e.key, len(sources)))
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    return sports_source_rank.order_for_check(sources)[:MAX_SOURCES]


def sources_for(game, fetch=None, env=None, setting=None, **kw):
    """The switch in front of find(): [] (and no request at all) unless enabled()."""
    if not enabled(env, setting):
        return []
    import own_proxy
    kw.setdefault('proxy', own_proxy.shared())
    return find(game, fetch or real_fetch, **kw)


def real_fetch(url, headers=None, timeout=STEP):
    """The phone's fetch: public addresses only, redirects checked, 1 MB cap (sports_independent.fetch)."""
    return si.fetch(url, (headers or {}).get('Referer') or si.BASE + '/', timeout)
