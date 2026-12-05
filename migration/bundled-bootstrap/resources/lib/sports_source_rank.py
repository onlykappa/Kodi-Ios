"""Pick which sports sources to look at first, then rank them by what the look found (owner, 2026-12-05).

Two steps, free of Kodi so they are tested here:
  1. guess(): a cheap score from what the scraper already knows without opening the stream: how many people are watching it right
     now, whether it says HD, the language, and this phone's own record (sports_stream_health). It only sets the order of checking.
  2. peek(): the first bytes of a stream's playlist say the picture size and bitrate for free, so most sources are judged by one small
     request. Then rank(): measured result first (Ready > Slow > Not checked > Failed); inside Ready the picture, then how fast it
     started, then the guess.
"""
import math
import re

READY, SLOW, UNCHECKED, FAILED = 'ready', 'slow', 'unchecked', 'failed'
STATE_ORDER = {READY: 0, SLOW: 1, UNCHECKED: 2, FAILED: 3}
LANGS_PREFERRED = ('english', 'en')
_VIEWERS = re.compile(r'(\d[\d,\.]*)\s*(k?)\s*viewers?', re.I)
_HEIGHT = re.compile(r'(\d{3,4})\s*p\b', re.I)


def viewers(source):
    """People watching right now, when the provider says so ('Stream 1 [English, HD, 1,234 viewers]'); 0 when it does not."""
    name = str((source or {}).get('name') or '')
    m = _VIEWERS.search(name)
    if not m:
        return int(source.get('viewers') or 0) if isinstance(source, dict) and str(source.get('viewers') or '').isdigit() else 0
    n = float(m.group(1).replace(',', ''))
    return int(n * 1000) if m.group(2) else int(n)


def claimed_height(source):
    """Picture height the provider claims (480/720/1080); 'HD' alone counts as 720, 'SD' as 480; 0 when unsaid."""
    name = str((source or {}).get('name') or '')
    m = _HEIGHT.search(name)
    if m:
        return int(m.group(1))
    low = name.lower()
    if 'hd' in low.replace('hdr', ''):
        return 720
    return 480 if 'sd' in low else 0


def guess(source, record=None):
    """Higher means look at it sooner. Viewers count most (a stream nobody watches is usually dead), then the claimed picture, then this phone's record."""
    people = viewers(source)
    score = math.log10(people + 1) * 10          # 1 viewer 3, 100 viewers 20, 10,000 viewers 40
    score += claimed_height(source) / 100        # 720p adds 7
    name = str((source or {}).get('name') or '').lower()
    if any(w in name for w in LANGS_PREFERRED):
        score += 3
    record = record or {}
    worked, failed = int(record.get('ok') or 0), int(record.get('fail') or 0)
    if worked + failed:
        score += 20 * (worked - failed) / (worked + failed + 2)   # a long good record beats a single lucky play
    return round(score, 3)


def order_for_check(sources, records=None):
    """The sources, most promising first. Stable: ties keep the order the scraper gave."""
    records = records or {}
    ranked = sorted(enumerate(sources), key=lambda p: (-guess(p[1], records.get(p[1].get('id'))), p[0]))
    return [s for _, s in ranked]


def peek(playlist_text):
    """What a playlist's first bytes say, no video fetched: {'height','bandwidth','live','segments'} or None when it is not a playlist.
    A master playlist gives the best variant's size and bitrate; a media playlist says whether it is live and how many segments wait."""
    text = playlist_text or ''
    if not text.lstrip().startswith('#EXTM3U'):
        return None
    best_h = best_bw = 0
    for line in text.splitlines():
        if line.startswith('#EXT-X-STREAM-INF'):
            bw = re.search(r'(?<![A-Z-])BANDWIDTH=(\d+)', line)
            res = re.search(r'RESOLUTION=\d+x(\d+)', line)
            best_bw = max(best_bw, int(bw.group(1)) if bw else 0)
            best_h = max(best_h, int(res.group(1)) if res else 0)
    segments = sum(1 for line in text.splitlines() if line.startswith('#EXTINF'))
    return {'height': best_h, 'bandwidth': best_bw, 'live': '#EXT-X-ENDLIST' not in text, 'segments': segments}


def judge(peeked, seconds, slow_after=4.0):
    """(state, height) from one peek and how long it took. Nothing playable is Failed; a live list with no segments yet, or an answer slower than slow_after seconds, is Slow."""
    if not peeked:
        return FAILED, 0
    if peeked['segments'] == 0 and not peeked['height']:
        return SLOW, 0
    return (SLOW if seconds > slow_after else READY), peeked['height']


def rank(sources, results, records=None):
    """Final order. results: {source id: {'state','height','seconds'}}; a source with no result is Not checked. Ready > Slow > Not checked > Failed;
    inside Ready: taller picture, faster start, then the guess. Returns (ordered sources, set of ids that moved up from where they were)."""
    records = records or {}

    def key(pair):
        i, s = pair
        r = results.get(s.get('id')) or {}
        state = r.get('state') or UNCHECKED
        return (STATE_ORDER[state], -int(r.get('height') or 0), float(r.get('seconds') or 0), -guess(s, records.get(s.get('id'))), i)

    ordered = [s for _, s in sorted(enumerate(sources), key=key)]
    before = {s.get('id'): i for i, s in enumerate(sources)}
    moved = {s.get('id') for i, s in enumerate(ordered) if before[s.get('id')] > i}
    return ordered, moved
