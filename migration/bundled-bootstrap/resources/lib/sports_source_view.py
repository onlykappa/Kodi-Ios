"""What a game page shows for its sources (owner mockup, docs/design/sports-sources-mockups.html, round four, 2026-12-05). Free of Kodi, so it is tested here.

Our sources are just "Source 1, 2, 3": no provider names. While they are looked at one after another, in a best-guess order, the page shows a loading button and no Play. When the
top sources are checked (or SETTLE seconds have passed) the list is sorted by what was measured (sports_source_rank) and Play appears and plays the top row.
"""
import re

import sports_source_check as check
import sports_source_rank as rank_mod

SETTLE = 15          # seconds after the sources were found that the loading button may stay
TOP = 3              # rows shown before "Show more sources"
WHY = {'could not open': 'No stream came back', 'the playlist has no video': 'No video in the stream', 'the picture list did not load': 'The picture list did not load',
       'no video came': 'No video came', 'almost no video came': 'Almost no video came', 'too slow': 'Too slow'}
_HEIGHT = re.compile(r'^\d{3,4}p$')


def _why(result):
    text = str((result or {}).get('why') or '').strip()
    if text.startswith('no answer'):
        return 'No stream came back'
    return WHY.get(text, 'No stream came back')


def _quality(source, result):
    height = int((result or {}).get('height') or 0)
    if height:
        return '%dp' % height
    claimed = str(source.get('quality') or '').strip()
    return claimed if _HEIGHT.match(claimed) else ''


def build(sources, results, now, found_at, checking, wanted, searching=False, expanded=False, records=None, finished=False):
    """Rows, the button above them and the order Play follows.

    sources: the game's sources, best guess first. results: {source key: saved check result}. checking: a check is running now. wanted: this page checks at all (setting, Wi-Fi, the
    game is on or close). finished: the checker ran out of sources to look at. found_at: when sources first appeared (None while none). Returns a dict: action ('finding' | 'checking' | 'play' | ''), action_text, note, rows, order,
    shown (the rows on screen), more ('' | 'Show more sources · N' | 'Show fewer'), count, bar (0-10 tenths of the checks done)."""
    out = {'action': '', 'action_text': '', 'note': '', 'rows': [], 'order': [], 'shown': [], 'more': '', 'count': '', 'bar': 0}
    if not sources:
        if searching:
            out.update(action='finding', action_text='Finding sources', note='Sources appear here as they are found')
        return out
    results = results or {}
    total = len(sources)
    targets = min(total, check.TARGET)
    done = [s for s in sources if check.fresh(results.get(check.source_key(s)), now) or results.get(check.source_key(s))]
    working = [s for s in done if (results.get(check.source_key(s)) or {}).get('state') == check.WORKING]
    settled = (not wanted) or finished or len(working) >= targets or len(done) >= total or (found_at is not None and now - found_at >= SETTLE)
    if wanted and not settled:   # being looked at one after another, best guess first: nothing is sorted yet
        k = min(targets, len(done) + 1)
        out.update(action='checking', action_text='Checking sources · %d of %d' % (k, targets), note='Checking each one, best guess first',
                   bar=int(round(10.0 * len(done) / max(1, total))))
        ordered, moved = list(sources), set()
        current = next((s for s in ordered if not results.get(check.source_key(s))), None)
    else:
        ordered, moved = rank_mod.rank(sources, results, records)
        current = None
        out.update(action='play', action_text='Play', note='Plays Source 1' if ordered else '', bar=10 if wanted else 0)
    rows = []
    for n, s in enumerate(ordered):
        key = check.source_key(s)
        result = results.get(key)
        state = (result or {}).get('state')
        if state == check.WORKING:
            pill = 'ready'
        elif state == check.SLOW:
            pill = 'slow'
        elif state == check.DEAD:
            pill = 'failed'
        elif current is not None and s is current and checking:
            pill = 'checking'
        elif out['action'] == 'checking':
            pill = 'waiting'
        else:
            pill = 'notchecked'
        rows.append({'source': s, 'name': 'Source %d' % (n + 1), 'quality': _quality(s, result), 'pill': pill, 'why': _why(result) if pill == 'failed' else '',
                     'moved': key in moved and out['action'] == 'play'})
    out['rows'], out['order'] = rows, ordered
    out['shown'] = rows if expanded or len(rows) <= TOP else rows[:TOP]
    out['count'] = ('Top %d' % TOP if len(rows) > TOP and not expanded else str(len(rows)))
    out['more'] = '' if len(rows) <= TOP else 'Show fewer' if expanded else 'Show more sources · %d' % (len(rows) - TOP)
    return out
