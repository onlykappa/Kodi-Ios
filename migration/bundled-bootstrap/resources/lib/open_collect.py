"""The service's side of the open record (open_facts): at the first picture, ask Kodi what is playing and the app's caches what they did, and build the record's fields.

Everything Kodi- or app-specific is imported inside the functions and wrapped: a missing piece leaves its field out; nothing here may raise into playback. The numbers are the
ones the owner asked for (2026-12-15): title, kind, file, source and route, size, container, codec, resolution, bitrate, duration, fragment index, open number, cache layers,
stage times, requests and bytes read before the picture, network, whether the Drive proxy was warm."""
import re
import urllib.parse

_BASE = {}      # counters of the Drive proxy when the open began (taken by `baseline`)


def _drive_server():
    import drive_proxy
    return drive_proxy.CURRENT[0] if drive_proxy.CURRENT else None


def baseline(home=None):
    """Called once when an open starts (the service sees the mark): the proxy's request counters, so the record can say how many requests and warm answers THIS open had."""
    try:
        server = _drive_server()
        stats = server.stats if server is not None else None
        _BASE.clear()
        if stats is not None:
            with stats.lock:
                _BASE.update(requests=stats.requests, warm=stats.warm_hits)
    except Exception:
        _BASE.clear()


def _drive_id(playing):
    parts = urllib.parse.urlsplit(str(playing or '').split('|', 1)[0])
    pieces = parts.path.split('/')
    if parts.hostname in ('127.0.0.1', 'localhost') and len(pieces) >= 3 and pieces[1] == 'drive':
        return urllib.parse.unquote(pieces[2])
    return ''


def probe(home, xbmc, xbmcvfs=None):
    """What the service sees at the first picture. Each part is optional."""
    out = {}
    try:
        playing = xbmc.Player().getPlayingFile()
    except Exception:
        playing = ''
    out['playing'] = playing
    for key, label in (('title', 'VideoPlayer.Title'), ('show', 'VideoPlayer.TVShowTitle'), ('season', 'VideoPlayer.Season'), ('episode', 'VideoPlayer.Episode'),
                       ('vcodec', 'VideoPlayer.VideoCodec'), ('res', 'VideoPlayer.VideoResolution')):
        try:
            value = xbmc.getInfoLabel(label)
            if value:
                out[key] = value
        except Exception:
            pass
    try:
        out['duration'] = float(xbmc.Player().getTotalTime())
    except Exception:
        pass
    try:
        import cache_tune
        out['net'] = cache_tune.link_kind()
    except Exception:
        pass
    drive_id = _drive_id(playing)
    try:
        if drive_id:
            server = _drive_server()
            handler = server.RequestHandlerClass if server is not None else None
            info = (handler.sizes.get(drive_id) if handler is not None else None) or ()
            if info:
                out['size'] = int(info[0])
            if handler is not None and getattr(handler, 'indices', None) is not None:
                out['indexed'] = bool(drive_id in handler.indices.entries)
            stats = server.stats if server is not None else None
            if stats is not None and _BASE:
                with stats.lock:
                    out['reqs'] = max(0, stats.requests - _BASE.get('requests', 0))
                    out['proxy_warm'] = stats.warm_hits - _BASE.get('warm', 0) > 0
        elif str(playing).startswith(('http://127.0.0.1', 'http://localhost')):
            import remote_media
            counters = remote_media.stats(home) or {}
            if counters.get('size'):
                out['size'] = int(counters['size'])
            out['reqs'] = int(counters.get('http_requests') or 0)
            out['bytes'] = int(counters.get('read_bytes') or 0)
        elif playing and not str(playing).startswith(('http', 'plugin', 'special')) and xbmcvfs is not None:
            import os
            path = xbmcvfs.translatePath(playing)
            if os.path.isfile(path):
                out['size'] = os.path.getsize(path)
    except Exception:
        pass
    return out


def fields(home, xbmc, xbmcvfs, via, ready, picture):
    """The open record's fields (an ordered dict), or {} when something unexpected goes wrong."""
    try:
        import open_facts
        facts = open_facts.read(home)
        seen = probe(home, xbmc, xbmcvfs)
        stages = {key[2:]: value for key, value in facts.items() if key.startswith('s_')}
        name = facts.get('file') or open_facts.file_name(seen.get('playing'))
        key = open_facts.identity({'kind': facts.get('kind'), 'title': facts.get('title') or seen.get('show') or seen.get('title'),
                                   'season': facts.get('season') or seen.get('season'), 'episode': facts.get('episode') or seen.get('episode')}, name)
        if seen.get('proxy_warm') and 'drive_warm' not in str(facts.get('caches') or ''):
            open_facts.hit(home, 'drive_warm')
            facts = open_facts.read(home)
        return open_facts.build(facts, seen, stages, via, ready, picture, open_facts.open_number(key))
    except Exception:
        return {}
