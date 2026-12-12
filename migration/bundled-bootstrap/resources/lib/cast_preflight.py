"""Is the movie's link fast enough to cast? (owner, 2026-12-05, iPhone 16 log d4a26dc8: a 20 GB 4K film arrived at 0.3-1 MB/s, so the TV played 30 seconds and failed.)

Casting converts on the phone in 6-second pieces, so the link has to deliver each piece in under 6 seconds: its speed has to be about the film's own bitrate (file size over
running time). A short ranged read before the TV is asked measures the link; if it is clearly too slow the person is told at once, with a smaller version suggested, instead of
after 30 seconds of failing. Free of Kodi: `fetch` is passed in.
"""
import time

WANT = 3 * 1048576        # bytes read to measure
BUDGET = 4.0              # seconds the read may take
MARGIN = 1.5              # a link slower than this many times the needed speed is too slow: the cast reads video and audio together over the one link,
                          # and owner logs a75121c1/c16d6969/f2c222da (debrid, 1.1-1.5 MB/s for a 1.3 MB/s film) took 36-95 s to start or never did
MIN_NEED = 1048576        # a film needing under 1 MB/s (about 8 Mbps) is never measured: small files and 1080p copes
MIN_BYTES = 262144        # fewer bytes than this in the budget is a stalled link, not a measurement


def fetch(url, timeout=BUDGET, want=WANT, clock=time.monotonic):
    """(bytes read, seconds, total size of the file or 0). Ranged read of the start of the file; never raises (a failure is 0 bytes)."""
    import urllib.request
    began = clock()
    got, total = 0, 0
    try:
        request = urllib.request.Request(url.split('|', 1)[0], headers={'Range': 'bytes=0-%d' % (want - 1), 'User-Agent': 'Kodi'})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            span = response.headers.get('Content-Range') or ''
            if '/' in span:
                tail = span.rsplit('/', 1)[1]
                total = int(tail) if tail.isdigit() else 0
            elif response.status == 200:
                total = int(response.headers.get('Content-Length') or 0)
            while got < want and clock() - began < timeout:
                block = response.read(min(65536, want - got))
                if not block:
                    break
                got += len(block)
    except Exception:
        pass
    return got, max(clock() - began, 0.001), total


def check(url, duration, probe=fetch):
    """None when it need not (or cannot) be judged, else {'rate','need','slow'} in bytes per second."""
    try:
        duration = float(duration)
    except (TypeError, ValueError):
        return None
    if duration <= 60 or not url:
        return None
    got, seconds, total = probe(url)
    if not total:
        return None
    need = total / duration
    if need < MIN_NEED:
        return None
    rate = got / seconds
    return {'rate': rate, 'need': need, 'slow': got < MIN_BYTES or rate < need * MARGIN}


def words(result):
    """One plain sentence for the card: what the link gives, what the film needs."""
    return ('Reading this movie is too slow to cast: the link gives about %.1f MB/s and it needs about %.1f MB/s. A smaller version (1080p or 720p) usually works.'
            % (result['rate'] / 1048576, result['need'] / 1048576))
