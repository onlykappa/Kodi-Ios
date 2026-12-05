"""What a game page shows for its streams (approved mockup docs/design/sports-streams-mockups.html, 5 frames, 2026-12-05). Free of Kodi, so it is tested here.

Rows lead with what matters, not a number: the picture (1080p, a small HD for 720p and up), then "6.1 Mb/s · 214 watching". A value that is not known is left out of the row,
never made up: the speed exists only for a stream that was measured (sports_source_check), the watchers only where the source says so (sports_source_rank.viewers), the picture
only from the measurement or the source's own claim. No source names, no language. Every stream is ranked together by what is best (sports_source_rank.rank), whichever
scraper or add-on it came from.

The big button: "Finding a good stream" (not pressable) until a stream measured at GOOD_KBPS or more is ready, then Play with that stream's line under it, switching to a better one
if one turns up before it is pressed. SLOW_AFTER seconds with nothing that fast: "Play anyway" and an orange note. Streams that can only be judged by playing them (The Crew, The
Loop) cannot be measured: they are listed with what is known and play after the measurable ones are done.
"""
import re

import sports_source_check as check
import sports_source_rank as rank_mod

GOOD_KBPS = 2000                              # a stream measured at 2 Mb/s or more is "good": Play turns white for it
SPEED_BARS = ((4000, 3), (2000, 2), (1, 1))   # (kbps at or above, bars lit): green 3 (4 Mb/s and up), yellow 2 (2 to under 4), red 1 (under 2). One place for the thresholds.
SLOW_AFTER = 20                               # seconds after the first stream was found before "Play anyway"
SETTLE = SLOW_AFTER                           # (kept for sports_game's found_at note)
TOP = 3                                       # rows shown before "Show N more"
HD_FROM = 720                                 # the small HD mark from this picture height
_HEIGHT = re.compile(r'^(\d{3,4})p$')


def bars_for(kbps):
    """0 to 3 lit bars for a measured speed; 0 when there is no measurement."""
    kbps = int(kbps or 0)
    for floor, bars in SPEED_BARS:
        if kbps >= floor:
            return bars
    return 0


def _height(source, result):
    height = int((result or {}).get('height') or 0)
    if height:
        return height
    m = _HEIGHT.match(str(source.get('quality') or '').strip())
    return int(m.group(1)) if m else rank_mod.claimed_height(source)


def _speed(result):
    """Measured kbps, or 0 when this stream was not measured (a dead or unmeasured one has no speed to show)."""
    if (result or {}).get('state') in (check.WORKING, check.SLOW):
        return int(result.get('kbps') or 0)
    return 0


def _meta(kbps, people):
    parts = []
    if kbps:
        parts.append('%.1f Mb/s' % (kbps / 1000.0))
    if people:
        parts.append('{:,} watching'.format(people))
    return ' · '.join(parts)


def _line(row):
    """'1080p · 6.1 Mb/s · 214 watching' for under the big button: only what is known."""
    return ' · '.join(x for x in (row['title'] if row['height'] else '', row['meta']) if x)


def build(sources, results, now, found_at, checking, wanted, searching=False, expanded=False, records=None, finished=False):
    """Rows, the button above them and the order Play follows.

    sources: the game's sources. results: {source key: saved check result}. checking: a check is running now. wanted: this page checks at all (setting, Wi-Fi, the game is on or
    close). finished: the checker ran out of sources to look at. found_at: when sources first appeared (None while none). Returns a dict: action ('finding' | 'play' | 'slow' | ''),
    action_text, note, note_tone ('' | 'slow'), rows, order, shown, more, count, head, bar (0-10 tenths of the checks done), best (the row Play uses, or -1)."""
    out = {'action': '', 'action_text': '', 'note': '', 'note_tone': '', 'rows': [], 'order': [], 'shown': [], 'more': '', 'count': '', 'head': '', 'bar': 0, 'best': -1}
    if not sources:
        if searching:
            out.update(action='finding', action_text='Finding a good stream', note='Play turns on as soon as a good one is ready', head='Looking…', bar=1)
        return out
    results = results or {}
    import sports_source_probe as probe_mod
    ordered, _moved = rank_mod.rank(sources, results, records)
    current = None
    rows = []
    for s in ordered:
        key = check.source_key(s)
        result = results.get(key)
        state = (result or {}).get('state')
        if state == check.DEAD:
            continue                                   # a stream that did not answer is not listed: nothing useful to show for it
        measurable = bool(wanted) and probe_mod.checkable(s)
        kbps = _speed(result)
        if state in (check.WORKING, check.SLOW) or not measurable:
            pill = 'ready'                             # measured, or one that can only be judged by playing it: listed with what is known
        elif current is None and checking:
            pill, current = 'checking', s
        else:
            pill = 'waiting'
        height = _height(s, result)
        rows.append({'source': s, 'title': '%dp' % height if height else 'Stream', 'height': height, 'hd': height >= HD_FROM, 'kbps': kbps, 'bars': bars_for(kbps),
                     'meta': _meta(kbps, rank_mod.viewers(s)), 'pill': pill, 'measured': bool(kbps)})
    out['rows'], out['order'] = rows, [r['source'] for r in rows]
    if not rows:
        return out
    pending = sum(1 for r in rows if r['pill'] in ('checking', 'waiting'))
    ready = sum(1 for r in rows if r['pill'] == 'ready')
    done = ready + len([1 for s in ordered if (results.get(check.source_key(s)) or {}).get('state') == check.DEAD])
    out['bar'] = 10 if not pending else int(round(10.0 * done / max(1, len(ordered))))
    out['head'] = ('%d ready · %d checking' % (ready, pending)) if pending else '%d found' % len(rows)
    best = rows[0]
    waited = (now - found_at) if found_at is not None else 0
    measured = [r for r in rows if r['measured']]
    unmeasured = [r for r in rows if r['pill'] == 'ready' and not r['measured']]
    good = next((r for r in rows if r['kbps'] >= GOOD_KBPS), None)   # the best-ranked stream that was measured fast enough: Play uses it, the filled button marks it
    if good is not None:
        best = good
        out.update(action='play', action_text='Play', note=_line(best))
    elif pending and waited < SLOW_AFTER and not finished:
        note = 'Best so far %s, still looking' % _line(measured[0]) if measured else 'Play turns on as soon as a good one is ready'
        out.update(action='finding', action_text='Finding a good stream', note=note)
    elif measured:
        best = measured[0]
        out.update(action='slow', action_text='Play anyway', note='Slow · %s, may buffer' % _line(best), note_tone='slow')
    elif unmeasured:
        best = unmeasured[0]
        out.update(action='play', action_text='Play', note=_line(best))
    else:
        out.update(action='finding', action_text='Finding a good stream', note='Play turns on as soon as a good one is ready')
    out['best'] = rows.index(best)
    out['shown'] = rows if expanded or len(rows) <= TOP else rows[:TOP]
    out['count'] = out['head']
    out['more'] = '' if len(rows) <= TOP else 'Show fewer' if expanded else 'Show %d more' % (len(rows) - TOP)
    return out
