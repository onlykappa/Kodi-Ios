"""The detail of a race weekend for the game page (owner reference screenshots, 2026-11-27): each session's finishing order with the drivers' photos, the weekend's
schedule and the championship standings. ESPN's public scoreboard and standings feeds carry these for Formula 1 (no lap times, tyres or odds: they are not in them,
so none are drawn). Pure: `build()` takes the two JSON bodies, `fetch()` is the only network call. The result is plain data like sports_game_detail's:
{'kind': 'racing', 'state': 'pre'|'in'|'post', 'sessions': [{'name', 'state', 'when', 'order': [{'name', 'photo'}]}], 'drivers': [...], 'teams': [...], 'info': {...}}."""
import re
import time

SCOREBOARD = 'https://site.api.espn.com/apis/site/v2/sports/%s/scoreboard'
STANDINGS = 'https://site.api.espn.com/apis/v2/sports/%s/standings'
HEADSHOT = 'https://a.espncdn.com/combiner/i?img=/i/headshots/rpm/players/full/%s.png&w=96&h=70'
PATHS = ('racing/f1',)
SESSION_NAMES = {'FP1': 'Practice 1', 'FP2': 'Practice 2', 'FP3': 'Practice 3', 'Qual': 'Qualifying', 'Race': 'Race', 'SQ': 'Sprint Qualifying', 'Sprint': 'Sprint'}
MAX_ORDER, MAX_STANDING = 22, 10
_cache = {}


def _text(v):
    return str(v or '').strip()


def _epoch(iso):
    from datetime import datetime, timezone
    try:
        return int(datetime.strptime(str(iso).replace('Z', '+0000'), '%Y-%m-%dT%H:%M%z').astimezone(timezone.utc).timestamp())
    except Exception:
        return None


def photo(athlete_id):
    return HEADSHOT % athlete_id if re.match(r'^\d+$', str(athlete_id or '')) else ''


def sessions(event):
    out = []
    for c in event.get('competitions') or []:
        abbr = _text((c.get('type') or {}).get('abbreviation'))
        state = _text(((c.get('status') or {}).get('type') or {}).get('state')) or 'pre'
        order = []
        for r in sorted(c.get('competitors') or [], key=lambda r: r.get('order') or 999):
            a = r.get('athlete') or {}
            name = _text(a.get('shortName') or a.get('displayName'))
            if name and r.get('order'):
                order.append({'name': name, 'photo': photo(r.get('id'))})
        out.append({'name': SESSION_NAMES.get(abbr, abbr or 'Session'), 'state': state, 'start': _epoch(c.get('date')), 'order': order})
    return out


def _standing(group, who):
    rows = []
    for e in (group.get('standings') or {}).get('entries') or []:
        stats = {s.get('name'): s for s in e.get('stats') or []}
        rank = int(float((stats.get('rank') or {}).get('value') or 0))
        pts = _text((stats.get('championshipPts') or stats.get('points') or {}).get('displayValue'))
        a, t = e.get('athlete') or {}, e.get('team') or {}
        name = _text(a.get('shortName') or a.get('displayName') or t.get('displayName'))
        if rank and name:
            rows.append({'rank': rank, 'name': name, 'points': pts, 'photo': photo(a.get('id')) if a else ''})
    rows.sort(key=lambda r: r['rank'])
    return rows[:MAX_STANDING]


def build(scoreboard, standings, event_id):
    """The weekend's detail, or None when the scoreboard does not have this event."""
    try:
        event = next(e for e in (scoreboard or {}).get('events') or [] if str(e.get('id')) == str(event_id))
    except StopIteration:
        return None
    ss = sessions(event)
    states = [s['state'] for s in ss]
    state = 'in' if 'in' in states else 'pre' if all(x == 'pre' for x in states) else 'post' if all(x == 'post' for x in states) else 'in'
    circuit = event.get('circuit') or {}
    addr = circuit.get('address') or {}
    comps = event.get('competitions') or []
    tv = ', '.join(dict.fromkeys(n for c in comps[-1:] for b in c.get('broadcasts') or [] for n in b.get('names') or []))
    drivers = teams = []
    for g in (standings or {}).get('children') or []:
        if 'Driver' in _text(g.get('name')):
            drivers = _standing(g, 'driver')
        elif 'Constructor' in _text(g.get('name')):
            teams = _standing(g, 'team')
    return {'kind': 'racing', 'state': state, 'name': _text(event.get('name')), 'sessions': ss, 'drivers': drivers, 'teams': teams,
            'info': {'tv': tv, 'venue': _text(circuit.get('fullName')), 'place': ', '.join(x for x in (addr.get('city'), addr.get('country')) if x)}}


def pictures(detail):
    urls = []
    for s in (detail or {}).get('sessions') or []:
        urls += [r['photo'] for r in s['order']]
    for r in (detail or {}).get('drivers') or []:
        urls.append(r['photo'])
    return list(dict.fromkeys(u for u in urls if u))


def fetch(path, event_id, get=None, now=None, live=False):
    """The weekend's detail (kept 15 s while live, 10 minutes otherwise), or None. Never raises."""
    now = time.time() if now is None else now
    key = (path, str(event_id))
    hit = _cache.get(key)
    if hit and now - hit[0] < (15 if live else 600):
        return hit[1]
    try:
        if get is None:
            import sports_espn
            get = sports_espn.fetch_json
        detail = build(get(SCOREBOARD % path), get(STANDINGS % path), event_id)
    except Exception:
        return None
    if detail is not None:
        _cache[key] = (now, detail)
    return detail
