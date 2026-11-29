"""What each source row on the game page says about the source (owner mockup, 2026-11-29: chips of the picture, a dot and a line of its track record, "Best" only from evidence).

All of it comes from what this phone has learned (sports_stream_health.Health: how often a source worked or failed, when, and the picture size, frame rate and bitrate Kodi reported once it
played). Nothing is guessed: a source that has not been played shows "Checked when played" and no measured chips; "Best" goes to one source that worked, with the best record and picture.
Free of Kodi, so it is tested here."""
import time

import sports_merge
import sports_stream_health as health_mod

GREEN, ORANGE, RED, GREY = 'green', 'orange', 'red', 'grey'
CHIP_KEYS = ('A', 'B', 'C')   # resolution, frame rate, bitrate: a row's chips keep that order


def ago_text(seconds):
    """'12 min ago' / '2 h ago' / 'yesterday' / '3 d ago' for the line under a source."""
    seconds = max(0, int(seconds))
    if seconds < 90:
        return 'just now'
    if seconds < 3600:
        return '%d min ago' % (seconds // 60)
    if seconds < 86400:
        return '%d h ago' % (seconds // 3600)
    if seconds < 2 * 86400:
        return 'yesterday'
    return '%d d ago' % (seconds // 86400)


def heading_text(searching, checked, now):
    """Beside "Sources": 'Checking…' while a search runs, then 'Checked 12 s ago' / 'Checked 2 min ago'."""
    if searching:
        return 'Checking…'
    if checked is None:
        return ''
    seconds = max(0, int(now - checked))
    if seconds < 60:
        return 'Checked %d s ago' % seconds if seconds >= 5 else 'Checked just now'
    if seconds < 3600:
        return 'Checked %d min ago' % (seconds // 60)
    return 'Checked %d h ago' % (seconds // 3600)


def record(item, now):
    """(line, dot colour) from one source's record ({'ok','fail','ok_at','fail_at','why',...}); a source never played is 'Checked when played'."""
    item = item or {}
    worked, failed = int(item.get('ok') or 0), int(item.get('fail') or 0)
    total = worked + failed
    if not total:
        return 'Checked when played', GREY
    last_ok, last_fail = float(item.get('ok_at') or 0), float(item.get('fail_at') or 0)
    when = ago_text(now - max(last_ok, last_fail))
    if not failed:
        return 'Worked %d of %d · %s' % (worked, total, when), GREEN
    if not worked:
        return 'Failed %d of %d · %s' % (failed, total, when), RED
    if last_fail > last_ok:   # it has not worked since it last failed: say why
        return 'Worked %d of %d · %s' % (worked, total, str(item.get('why') or '').strip() or when), ORANGE
    return 'Worked %d of %d · %s' % (worked, total, when), (GREEN if worked / total >= .75 else ORANGE)


def chips(item, reported=''):
    """[(key, text, strong)]: 'A' the picture size ('1080p', measured, else what the add-on reports), 'B' '30 fps', 'C' '4.8 Mbps'. A size is strong (green) from 1080p up."""
    item = item or {}
    out = []
    height = int(item.get('height') or 0)
    if height:
        out.append(('A', '%dp' % height, height >= 1080))
    elif reported:
        text = str(reported).strip()
        out.append(('A', text, any(x in text.lower() for x in ('1080', '2160', '4k'))))
    if item.get('fps'):
        out.append(('B', '%d fps' % int(item['fps']), False))
    if item.get('kbps'):
        out.append(('C', '%.1f Mbps' % (float(item['kbps']) / 1000), False))
    return out


def arrange(sources, data, now=None, reorder=True):
    """The sources in the order the page lists them, each with what its row says: [(source, info)], info = {'status','dot','chips','best'}.
    Best (one source at most) is the one that worked with the best score and is not known dead; it leads, the rest follow by score, a stable order for equal scores.
    `reorder=False` keeps the order given (nothing is known yet) and only fills in what each row says."""
    now = time.time() if now is None else now
    store = health_mod.Health(None, lambda: now)
    store.data = {str(k): v for k, v in (data or {}).items() if isinstance(v, dict)}
    quality = lambda source: sports_merge.quality_rank(source.get('quality'))
    ranked = sorted(sources, key=lambda s: -store.score(s.get('addon') or '', quality(s))) if reorder else list(sources)
    played = [s for s in ranked if (store.data.get(s.get('addon') or '') or {}).get('ok') and not store.dead(s.get('addon') or '')]
    best = played[0] if played else None
    if best is not None and reorder:
        ranked = [best] + [s for s in ranked if s is not best]
    out = []
    for source in ranked:
        item = store.data.get(source.get('addon') or '')
        status, dot = record(item, now)
        out.append((source, {'status': status, 'dot': dot, 'chips': chips(item, source.get('quality') or ''), 'best': source is best}))
    return out
