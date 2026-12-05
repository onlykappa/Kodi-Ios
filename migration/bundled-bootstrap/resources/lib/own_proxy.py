"""Local HTTP proxy for own sports sources (owner approved 2026-12-05). Stdlib only, Kodi-free, `fetch` injected. OFF unless own_sources is switched on.

Why: a StreamsCenter edge grant answers only its first 1-3 requests and then 403s for good, and its segments are PNG-wrapped MPEG-TS on a CDN. A player cannot use
that directly. So the player is pointed at 127.0.0.1 and this proxy:
  GET /live/<id>.m3u8      re-walks the embed chain for a FRESH grant (a playlist cached for CACHE seconds is reused so a player's repeat hits burn no grants; one
                           retry on failure; the last good playlist is served for STALE seconds more, then 502), rewrites every segment to /seg/<id>/<n>.ts
  GET /seg/<id>/<n>.ts     fetches that segment's CDN address (only one the proxy itself read from the playlist, by number, never a client-supplied URL), strips the
                           PNG wrapper (own_segment), checks for MPEG-TS sync bytes and the size cap, keeps a small LRU
Only public https addresses are followed (allow(), default sports_independent.public_url + https). Bound handler threads. 127.0.0.1 only, random port.
"""
import re
import secrets
import threading
import time
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urljoin, urlsplit

import own_segment
import sports_independent as si

CACHE = 2.0           # seconds a fetched playlist is reused
STALE = 12.0          # seconds past that the last good playlist may still be served when a refresh fails
SEED_TTL = 5.0        # seconds a playlist handed on by the verification walk may be used instead of a new walk
SEGMENT_MAX = 8 * 1024 * 1024
SEGMENT_KEEP = 12     # segments kept (LRU)
NUMBERS_KEEP = 96     # segment addresses remembered per stream
MAX_THREADS = 8
STREAM_MAX = 16
SEG_TIMEOUT = 10
_ID = re.compile(r'^[0-9a-f]{12}$')
_LIVE = re.compile(r'^/live/([0-9a-f]{12})\.m3u8$')
_SEG = re.compile(r'^/seg/([0-9a-f]{12})/(\d{1,9})\.ts$')


def default_allow(url):
    return urlsplit(str(url or '')).scheme == 'https' and si.public_url(url)


def default_fetch_bytes(url, headers, timeout, limit):
    """Public addresses only, redirects checked, at most `limit` bytes (+1 so an oversize answer is seen)."""
    import urllib.request
    request = urllib.request.Request(url, headers=dict({'User-Agent': 'Mozilla/5.0'}, **(headers or {})))
    with urllib.request.build_opener(si.PublicRedirect()).open(request, timeout=timeout) as answer:
        if not si.public_url(answer.geturl()):
            raise ValueError('invalid redirect')
        return answer.read(limit + 1)


def ts_ok(data):
    """MPEG-TS: sync byte at the start and (when long enough) at the next two packet starts."""
    if len(data) < 188 or data[0] != 0x47:
        return False
    return all(len(data) <= 188 * k or data[188 * k] == 0x47 for k in (1, 2))


class Stream:
    def __init__(self, embed, referer):
        self.embed, self.referer, self.sid = embed, referer, ''
        self.lock = threading.Lock()
        self.playlist, self.at = None, 0.0     # last rewritten playlist and when it was made
        self.page = None                        # the embed page that minted the last grant: asking it again is one hop, not the whole chain
        self.seed = None                        # (time, final url, body) handed on by the verification walk
        self.numbers = OrderedDict()            # segment address -> number (stable across refreshes)
        self.next = 0

    def number(self, address):
        if address not in self.numbers:
            self.numbers[address] = self.next
            self.next += 1
            while len(self.numbers) > NUMBERS_KEEP:
                self.numbers.popitem(last=False)
        return self.numbers[address]


class Proxy:
    def __init__(self, walk, fetch, fetch_bytes=default_fetch_bytes, allow=default_allow, clock=time.time, note=lambda text: None):
        """walk(fetch, embed_url, referer) -> (playlist url, referer, body) or None (own_sources.walk); fetch(url, headers) -> (final, text)."""
        self.walk, self.fetch, self.fetch_bytes, self.allow, self.clock, self.note = walk, fetch, fetch_bytes, allow, clock, note
        self.streams, self.by_key = OrderedDict(), {}
        self.segments = OrderedDict()
        self.lock = threading.Lock()
        self.seg_locks = {}
        self.slots = threading.BoundedSemaphore(MAX_THREADS)
        self.server = self.thread = None
        self.hits = {'walk': 0, 'segment': 0}

    # -- life
    def start(self):
        if self.server:
            return self.port
        proxy = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *args):
                pass

            def do_GET(self):
                if not proxy.slots.acquire(blocking=False):
                    return self.reply(503, b'busy')
                try:
                    code, kind, body = proxy.handle(self.path)
                except Exception:
                    code, kind, body = 502, 'text/plain', b'error'
                finally:
                    proxy.slots.release()
                self.reply(code, body, kind)

            def reply(self, code, body, kind='text/plain'):
                self.send_response(code)
                self.send_header('Content-Type', kind)
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Connection', 'close')
                self.end_headers()
                self.wfile.write(body)

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': .2}, daemon=True)
        self.thread.start()
        return self.port

    def stop(self):
        server, self.server = self.server, None
        if server:
            server.shutdown()
            server.server_close()
        if self.thread:
            self.thread.join(2)
            self.thread = None

    # -- registration
    def open(self, embed, referer):
        """Local playlist address for an embed address (one stream per embed+referer). Starts the server when needed."""
        port = self.start()
        stream = self.open_stream(embed, referer)
        return 'http://127.0.0.1:%d/live/%s.m3u8' % (port, self.sid_of(stream))

    def seed(self, embed, referer, final, body):
        """The playlist the verification walk already fetched: the next refresh uses it instead of spending a grant."""
        self.open_stream(embed, referer).seed = (self.clock(), final, body)

    def open_stream(self, embed, referer):
        with self.lock:
            sid = self.by_key.get((embed, referer))
            if sid is None:
                sid = secrets.token_hex(6)
                self.by_key[(embed, referer)] = sid
                self.streams[sid] = Stream(embed, referer)
                self.streams[sid].sid = sid
                while len(self.streams) > STREAM_MAX:
                    _, gone = self.streams.popitem(last=False)
                    self.by_key.pop((gone.embed, gone.referer), None)
            return self.streams[sid]

    # -- requests
    def handle(self, path):
        path = path.split('?', 1)[0]
        m = _LIVE.match(path)
        if m:
            return self.live(m.group(1))
        m = _SEG.match(path)
        if m:
            return self.segment(m.group(1), int(m.group(2)))
        return 404, 'text/plain', b'not found'

    def stream_of(self, sid):
        with self.lock:
            return self.streams.get(sid) if _ID.match(sid) else None

    def live(self, sid):
        stream = self.stream_of(sid)
        if stream is None:
            return 404, 'text/plain', b'unknown stream'
        with stream.lock:
            now = self.clock()
            if stream.playlist is not None and now - stream.at < CACHE:
                return 200, 'application/vnd.apple.mpegurl', stream.playlist
            found = None
            seed, stream.seed = stream.seed, None
            if seed and now - seed[0] < SEED_TTL:
                found = (seed[1], stream.referer, seed[2])
            tries = [] if found else ([(stream.page, urljoin(stream.page, '/'))] if stream.page else []) + [(stream.embed, stream.referer)] * 2
            for embed, referer in tries:
                self.hits['walk'] += 1
                try:
                    found = self.walk(self.fetch, embed, referer)
                except Exception:
                    found = None
                if found:
                    stream.page = found[1]          # the page that minted this grant: the next refresh starts there (one hop instead of the whole chain)
                    break
                if embed == stream.page:
                    stream.page = None              # the shortcut did not work: the full chain from now on
            playlist = self.rewrite(stream, found) if found else None
            if playlist is not None:
                stream.playlist, stream.at = playlist, self.clock()
                return 200, 'application/vnd.apple.mpegurl', playlist
            if stream.playlist is not None and now - stream.at < CACHE + STALE:
                self.note('own proxy: refresh failed, serving the last playlist')
                return 200, 'application/vnd.apple.mpegurl', stream.playlist
            return 502, 'text/plain', b'no playlist'

    def rewrite(self, stream, found):
        final, _, body = found
        lines = body.splitlines()
        if any(l.startswith('#EXT-X-STREAM-INF') for l in lines):      # a master list: the best picture's own list is the one to rewrite
            best, bandwidth = None, -1
            for i, line in enumerate(lines):
                if line.startswith('#EXT-X-STREAM-INF') and i + 1 < len(lines):
                    m = re.search(r'BANDWIDTH=(\d+)', line)
                    if int(m.group(1) if m else 0) > bandwidth:
                        bandwidth, best = int(m.group(1) if m else 0), urljoin(final, lines[i + 1].strip())
            if not best or not self.allow(best):
                return None
            try:
                final, body = self.fetch(best, {'Referer': stream.referer})
            except Exception:
                return None
            lines = body.splitlines()
        if not body.lstrip().startswith('#EXTM3U'):
            return None
        out, count = [], 0
        for line in lines:
            text = line.strip()
            if text and not text.startswith('#'):
                address = urljoin(final, text)
                if not self.allow(address):
                    return None                       # one address that is not a public https one: the whole playlist is refused, never partly followed
                out.append('/seg/%s/%d.ts' % (self.sid_of(stream), stream.number(address)))
                count += 1
            elif text.startswith(('#EXT-X-MAP', '#EXT-X-KEY', '#EXT-X-SESSION-KEY')):
                return None                           # init segments and encryption are not handled: never serve what cannot be played right
            else:
                out.append(line)
        return ('\n'.join(out) + '\n').encode() if count else None

    def sid_of(self, stream):
        return stream.sid

    def segment(self, sid, number):
        stream = self.stream_of(sid)
        if stream is None:
            return 404, 'text/plain', b'unknown stream'
        with stream.lock:
            address = next((a for a, n in stream.numbers.items() if n == number), None)
        if address is None or not self.allow(address):
            return 404, 'text/plain', b'unknown segment'
        key = (sid, number)
        with self.lock:
            if key in self.segments:
                self.segments.move_to_end(key)
                return 200, 'video/mp2t', self.segments[key]
            gate = self.seg_locks.setdefault(key, threading.Lock())
        with gate:                                    # two requests for one segment fetch it once
            with self.lock:
                if key in self.segments:
                    return 200, 'video/mp2t', self.segments[key]
            self.hits['segment'] += 1
            try:
                raw = self.fetch_bytes(address, {}, SEG_TIMEOUT, SEGMENT_MAX)
            except Exception:
                return 502, 'text/plain', b'segment unavailable'
            finally:
                with self.lock:
                    self.seg_locks.pop(key, None)
            if len(raw) > SEGMENT_MAX:
                return 502, 'text/plain', b'segment too large'
            ts = own_segment._strip_png(raw)
            if len(ts) > SEGMENT_MAX or not ts_ok(ts):
                return 502, 'text/plain', b'segment is not video'
            with self.lock:
                self.segments[key] = ts
                while len(self.segments) > SEGMENT_KEEP:
                    self.segments.popitem(last=False)
            return 200, 'video/mp2t', ts


_SHARED = None
_SHARED_LOCK = threading.Lock()


def shared():
    """The one proxy of this Kodi script, made on first use (never at import)."""
    global _SHARED
    with _SHARED_LOCK:
        if _SHARED is None:
            import atexit
            import own_sources
            _SHARED = Proxy(own_sources.walk, own_sources.real_fetch)
            atexit.register(stop_shared)
        return _SHARED


def stop_shared():
    global _SHARED
    with _SHARED_LOCK:
        proxy, _SHARED = _SHARED, None
    if proxy:
        proxy.stop()
