"""What one open was, for the open record (owner, 2026-12-15: the log of build 1366 had seven openings, 1.3 to 6.2 s, and no title, size or source, so nobody could say which open was which).

The plugin (own_play, ios_library, ios_watch_dialog), the cache (remote_media) and the service are different interpreters, so the facts travel in one Home window property,
`KodiIOS.OpenFacts`, a small JSON object: reset at the tap, noted by whoever knows something, read by the service at the first picture. Pure logic: no Kodi imports; the window
(getProperty / setProperty / clearProperty), the clock and the player probe are passed in.

Privacy: the on-device log may carry the title and the file name (the owner wants them), never an address, a query, a token, an account name or a Drive id: `clean` and `file_name` take
those out. Nothing here may raise into playback."""
import json
import re
import threading
import time
import urllib.parse

PROP = 'KodiIOS.OpenFacts'
LAYERS = ('resume_cache', 'drive_cache', 'source_list', 'link_cache', 'drive_warm')
OPENS = {}            # identity of a title -> how many times it was opened in this session
_lock = threading.Lock()
_LONG_ID = re.compile(r'[A-Za-z0-9_-]{24,}')   # a Drive id, a hash, a token: no release name has a 24-character run without a dot, space or bracket
CONTAINERS = {'mkv': 'mkv', 'mp4': 'mp4', 'm4v': 'mp4', 'mov': 'mov', 'avi': 'avi', 'webm': 'webm', 'ts': 'ts', 'm3u8': 'hls', 'mpd': 'dash'}
ORDER = ('open', 'via', 'type', 'route', 'net', 'title', 'kind', 'season', 'episode', 'file', 'size', 'container', 'vcodec', 'res', 'kbps', 'dur', 'frag_index', 'caches',
         't_find', 't_rank', 't_pick', 't_resolve', 't_handover', 't_first_block', 't_ready', 'kodi_s', 't_picture', 'reqs', 'bytes', 'proxy_warm')


def clean(text, limit=80):
    """One line of plain text: no control characters, no bar (the record's separator), no long id-like run, no address."""
    value = re.sub(r'(?i)\b[a-z][a-z0-9+.-]*://\S+', '~', str(text or ''))
    value = re.sub(r'[\x00-\x1f\x7f|]+', ' ', value)
    value = _LONG_ID.sub('~', value)
    return re.sub(r'\s+', ' ', value).strip()[:limit]


def file_name(path):
    """The name of the file as opened, from a path or an address: the last path part without its query. A Drive proxy address
    (`/drive/<id>/<name>`) gives the name part; a plugin address or a bare id gives '-'."""
    text = str(path or '').split('|', 1)[0]
    if not text:
        return '-'
    parts = urllib.parse.urlsplit(text)
    if parts.scheme == 'plugin':
        return '-'
    segments = [urllib.parse.unquote(s) for s in (parts.path if parts.scheme else text).replace('\\', '/').split('/') if s]
    if not segments:
        return '-'
    name = clean(segments[-1], 120)
    return name if name and name != '~' else '-'


def container_of(name):
    ext = str(name or '').rsplit('.', 1)[-1].lower() if '.' in str(name or '') else ''
    return CONTAINERS.get(ext, '-')


def source_type(playing, via=''):
    """Drive / debrid stream / downloaded / live / sports from what played and how the open started."""
    via = str(via or '').lower()
    if via == 'live':
        return 'live'
    if 'sport' in via:
        return 'sports'
    text = str(playing or '').split('|', 1)[0]
    parts = urllib.parse.urlsplit(text)
    if parts.scheme in ('http', 'https'):
        if parts.hostname in ('127.0.0.1', 'localhost') and parts.path.startswith('/drive/'):
            return 'Drive'
        return 'debrid stream'
    if parts.scheme == 'plugin':
        return 'Drive' if 'googledrive' in parts.netloc else 'plugin'
    return 'downloaded' if text else '-'


def route_of(playing, route=''):
    """proxy (the app's Drive proxy), prepared (a prepared copy), cache / direct (the stream hand-over, as remote_media logged it) or local."""
    text = str(playing or '').split('|', 1)[0]
    parts = urllib.parse.urlsplit(text)
    if parts.hostname in ('127.0.0.1', 'localhost') and parts.path.startswith('/drive/'):
        return 'prepared' if 'prepared' in parts.path.lower() else 'proxy'
    given = str(route or '').split(' ', 1)[0].strip()
    if given in ('cache', 'direct'):
        return given
    if parts.scheme in ('http', 'https'):
        return 'cache' if parts.hostname in ('127.0.0.1', 'localhost') else 'direct'
    return 'local' if text else '-'


def identity(facts, name=''):
    """What a title is, for counting its opens: kind, title, season and episode; else the file name."""
    title = clean(facts.get('title'), 60).lower()
    if title:
        return '%s:%s:%s:%s' % (facts.get('kind') or '', title, facts.get('season') or '', facts.get('episode') or '')
    return 'file:' + clean(name, 80).lower()


def open_number(key, counts=None):
    """first / second / third / 4th ... for this title in this session. Counts the call, so call it once per open."""
    table = OPENS if counts is None else counts
    with _lock:
        table[key] = table.get(key, 0) + 1
        n = table[key]
        if len(table) > 200:
            for old in list(table)[:50]:
                table.pop(old, None)
    return {1: 'first', 2: 'second', 3: 'third'}.get(n, '%dth' % n)


# -- the shared property -----------------------------------------------------------------------------------------------------------------

def read(home):
    try:
        data = json.loads(home.getProperty(PROP) or '{}')
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write(home, data):
    try:
        home.setProperty(PROP, json.dumps(data, sort_keys=True, separators=(',', ':'))[:4000])
    except Exception:
        pass


def reset(home):
    """A new open starts (the tap): forget the last one's facts."""
    try:
        home.clearProperty(PROP)
    except Exception:
        pass


def note(home, **fields):
    """Remember what is known now; later notes replace earlier ones of the same name. Only short plain values are kept."""
    try:
        data = read(home)
        for key, value in fields.items():
            if value is None or value == '':
                continue
            data[str(key)] = value if isinstance(value, (int, float, bool)) else clean(value, 120)
        _write(home, data)
    except Exception:
        pass


def hit(home, layer):
    """A cache layer answered during this open (one of LAYERS)."""
    try:
        data = read(home)
        layers = [x for x in str(data.get('caches') or '').split(',') if x]
        if layer not in layers:
            layers.append(layer)
        data['caches'] = ','.join(layers)
        _write(home, data)
    except Exception:
        pass


# -- the record --------------------------------------------------------------------------------------------------------------------------

def _num(value, digits=1):
    try:
        return ('%.' + str(digits) + 'f') % float(value)
    except (TypeError, ValueError):
        return None


def build(facts, probe, stages, via, ready, picture, number):
    """The fields of one open record as an ordered dict (only those known). `facts`: the property; `probe`: what the service saw at the first picture (playing, title,
    show, season, episode, vcodec, res, duration, size, net, reqs, bytes, proxy_warm, indexed); `stages`: seconds since the tap by mark name; `ready` / `picture`: seconds since the tap. Every `t_` field is a mark in seconds since the tap; `kodi_s` is a duration (streams ready minus hand-over)."""
    facts, probe, stages = facts or {}, probe or {}, stages or {}
    playing = probe.get('playing') or ''
    name = clean(facts.get('file'), 120) or file_name(playing)      # the facts come cleaned from `note`; cleaned again here so a hand-made dict cannot carry an id
    out = {'open': number, 'via': clean(via, 30) or '-'}
    out['type'] = facts.get('type') or source_type(playing, via)
    out['route'] = route_of(playing, facts.get('route'))
    out['net'] = probe.get('net') or '-'
    title = facts.get('title') or probe.get('show') or probe.get('title') or ''
    out['title'] = clean(title, 60) or '-'
    out['kind'] = facts.get('kind') or ('episode' if probe.get('show') else 'movie' if title else '-')
    season = facts.get('season') or probe.get('season')
    episode = facts.get('episode') or probe.get('episode')
    if season not in (None, '', 0, '0'):
        out['season'] = season
    if episode not in (None, '', 0, '0'):
        out['episode'] = episode
    out['file'] = name
    size = facts.get('size') or probe.get('size')
    try:
        size = int(size) if size else 0
    except (TypeError, ValueError):
        size = 0
    out['size'] = size if size > 0 else '-'
    out['container'] = container_of(name) if container_of(name) != '-' else facts.get('container') or '-'
    out['vcodec'] = clean(probe.get('vcodec'), 12) or '-'
    out['res'] = clean(probe.get('res'), 12) or '-'
    try:
        duration = float(probe.get('duration') or 0)
    except (TypeError, ValueError):
        duration = 0.0
    out['dur'] = int(duration) if duration > 0 else '-'
    out['kbps'] = int(size * 8 / duration / 1000) if size > 0 and duration > 0 else '-'
    indexed = probe.get('indexed')
    out['frag_index'] = '-' if indexed is None else 'yes' if indexed else 'no'
    out['caches'] = facts.get('caches') or 'none'
    for label, key in (('t_find', 'found'), ('t_rank', 'ranked'), ('t_pick', 'picked'), ('t_resolve', 'link'), ('t_handover', 'handover')):
        if _num(stages.get(key)) is not None:
            out[label] = _num(stages.get(key))
    if facts.get('first_block') is not None and _num(facts.get('first_block')) is not None:
        out['t_first_block'] = _num(facts.get('first_block'))
    if _num(ready) is not None:
        out['t_ready'] = _num(ready)
        if stages.get('handover') is not None and float(ready) >= float(stages['handover']):
            out['kodi_s'] = _num(float(ready) - float(stages['handover']))   # Kodi's own open: from being given the link to its streams being ready
    out['t_picture'] = _num(picture) or '-'
    if probe.get('reqs') is not None:
        out['reqs'] = probe['reqs']
    if probe.get('bytes') is not None:
        out['bytes'] = probe['bytes']
    if probe.get('proxy_warm') is not None:
        out['proxy_warm'] = 'yes' if probe['proxy_warm'] else 'no'
    return {key: out[key] for key in ORDER if key in out}


def text(fields):
    """' | key=value | key=value ...' for the end of the open record line."""
    return ''.join(' | %s=%s' % (key, str(value).replace('|', '/')) for key, value in fields.items())
