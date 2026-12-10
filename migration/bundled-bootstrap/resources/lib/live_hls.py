"""Hand Kodi one picture quality of a live HLS stream instead of the whole menu (ISSUE-762). No Kodi imports.

A live address is often a *master playlist*: a menu of five or six qualities. Kodi's player (FFmpeg) opens every entry of the menu before it shows a picture.
Owner log 032f4d3b (build 1122): two Pluto channels took 13.0 s and 13.3 s from "Creating Demuxer" to the first stream, twice. The same channel in the desktop
Kodi rig: 8.1 s from the master, 1.2 s from one variant of it (3 + 3 runs). Reading the menu in the app (0.6 s) and handing Kodi the one quality that suits a
phone saves about ten seconds. Kodi can no longer switch quality by itself on that stream; for a phone screen and a live channel that costs nothing visible.

pick(url) returns the address of that one variant, or '' when the stream should be left alone: not an HLS address, not a master playlist, a master that keeps
its sound in a separate rendition (a variant alone would play without sound), a read that failed or took too long.
"""
import re
import time
from urllib.parse import urljoin

MAX_BPS = 3500000          # the best quality at or under this; a phone screen needs no more, and a live edge is smoother
READ_SECONDS = 4           # the menu read gives up here and Kodi gets the original address
_BANDWIDTH = re.compile(r'(?<![A-Z-])BANDWIDTH=(\d+)')


def fetch(url, timeout=READ_SECONDS):
    """(text, final address after redirects) of a playlist."""
    import urllib.request
    request = urllib.request.Request(url, headers={'User-Agent': 'Lavf/60.16.100'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(400000).decode('utf-8', 'replace'), response.geturl()


def is_hls(url):
    return '.m3u8' in str(url).lower().split('?')[0] or 'm3u8' in str(url).lower()


def choose(text, base, max_bps=MAX_BPS):
    """The variant to play from a master playlist's text, as an absolute address; '' when there is no choice to make."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if not lines or not lines[0].startswith('#EXTM3U') or not any(l.startswith('#EXT-X-STREAM-INF') for l in lines):
        return ''
    if any(l.startswith('#EXT-X-MEDIA') and 'TYPE=AUDIO' in l and 'URI=' in l for l in lines):
        return ''                                   # sound lives in its own playlist: Kodi needs the master to join it
    variants = []
    for n, line in enumerate(lines[:-1]):
        if line.startswith('#EXT-X-STREAM-INF') and not lines[n + 1].startswith('#'):
            match = _BANDWIDTH.search(line)
            variants.append((int(match.group(1)) if match else 0, lines[n + 1]))
    if len(variants) < 2:
        return ''
    fits = [v for v in variants if 0 < v[0] <= max_bps]
    bps, uri = max(fits) if fits else min(v for v in variants if v[0] > 0) if any(v[0] > 0 for v in variants) else variants[0]
    return urljoin(base, uri)


def pick(url, reader=fetch, clock=time.monotonic):
    """(variant address or '', seconds the read took, why)."""
    if not is_hls(url):
        return '', 0.0, 'not an HLS address'
    start = clock()
    try:
        text, final = reader(url)
        chosen = choose(text, final)
    except Exception as error:     # noqa: BLE001 - never let a failed read stop a channel: Kodi gets the original address
        return '', clock() - start, 'read failed (%s)' % type(error).__name__
    return chosen, clock() - start, 'one quality' if chosen else 'left as it is'
