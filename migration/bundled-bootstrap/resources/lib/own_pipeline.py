"""Our own movie pipeline (Phase 1 of docs/TV-MOVIES-PIPELINE.md): find -> check -> rank -> resolve.

Kodi-free: every outside piece (search, debrid services, resolver, clock, log) is injected, so host tests run on saved fixtures and never touch a site.
The pieces it reuses are the ones the backup path already uses: `independent_sites.search_all` (the parallel, budgeted search), `debrid_pick.services`
(AllDebrid, then TorBox, with failover) and `integrated_stream.resolve` (add, wait, pick the file, unlock).

Log lines (xbmc.log, "Kodi iOS own: ..."): one per scraper (found N / empty / the typed outcome), one for the cache check, one for the ranking and one per
resolve attempt. Never a link, a token, a hash, a magnet or a release name.

Phase 1 plays only what a debrid service can serve now: rows marked cached, then unchecked ones (a short wait). Rows known to be uncached are
not started here (the "preparing" state and own peer streaming are later pieces); with no service signed in the result is `no_service`.
"""
import re
import time

CACHED, UNCHECKED, UNCACHED, UNKNOWN = 'cached', 'unchecked', 'uncached', 'unknown'
MAX_TRIES = 3                      # resolve attempts before giving up on the list
CACHED_SECONDS = 20                # a cached row resolves in a moment
UNCHECKED_SECONDS = 25             # an unchecked row may need the service to fetch it first
SEARCH_SECONDS = 25                # total search budget (the per-site timeouts live in independent_sites)
RESOLUTION = {'4k': 4, '1440p': 3, '1080p': 2, '720p': 1, '480p': 0, 'sd': 0}
SIZE_CAP_GB = 40.0                 # past this a file is a remux the phone struggles with (deck_picker.HEAVY_GB): bigger stops counting as better
AUDIO = re.compile(r'(?i)atmos|truehd|dts[-. ]?(hd|x)|ddp|dd\+|eac3|e-ac-3|ac3|dd5')
HDR = re.compile(r'(?i)\bhdr10\+?\b|\bhdr\b|\bdv\b|dolby[ .-]?vision')

PLAY, NO_SERVICE, NONE, FAILED, CANCELED = 'play', 'no_service', 'none', 'failed', 'canceled'


class Result(object):
    """kind is PLAY (url set), NO_SERVICE, NONE (nothing found or nothing playable), FAILED (every try failed) or CANCELED."""
    def __init__(self, kind, url='', item=None, why=''):
        self.kind, self.url, self.item, self.why = kind, url, item, why


def line(log, text):
    try:
        if log is None:
            import xbmc
            xbmc.log('Kodi iOS own: ' + text, xbmc.LOGINFO)
        else:
            log('Kodi iOS own: ' + text)
    except Exception:
        pass


def request_from_params(params):
    """The request for one movie from the plugin URL's values (title, year, tmdb, imdb). None when it cannot be identified."""
    import provider_fallback
    import source_match
    kind = params.get('type') or 'movie'
    if kind != 'movie':
        return None
    exp = source_match.expected('movie', [params.get('title') or ''], year=params.get('year'), imdb=params.get('imdb'), tmdb=params.get('tmdb'))
    request = provider_fallback.request_from_expected(exp, 'stream')
    request['integrated_stream'] = True
    return request if provider_fallback.eligible(request) else None


def size_gb(candidate):
    import provider_fallback
    return provider_fallback.size_gb(candidate)


def find(request, search_fn, cancel=None, timeout=SEARCH_SECONDS, log=None):
    """-> (candidates, report). `search_fn(request, cancel=, timeout=)` returns (outcome, candidates, {site: outcome}), like independent_sites.search_all.
    One line per site: how many rows it gave (or its typed outcome)."""
    outcome, found, report = search_fn(request, cancel=cancel, timeout=timeout)
    per = {}
    for item in found:
        per[item.get('site') or '?'] = per.get(item.get('site') or '?', 0) + 1
    for site in sorted(set(report) | set(per)):
        count = per.get(site, 0)
        line(log, 'find site=%s %s' % (_word(site), 'found=%d' % count if count else 'outcome=%s' % _word(report.get(site, 'empty'))))
    line(log, 'find total=%d outcome=%s' % (len(found), _word(outcome)))
    return list(found), report


def _word(value):
    return ''.join(c for c in str(value or '') if c.isalnum() or c in '-_.')[:30] or '?'


def check(items, pool, log=None):
    """Mark each row cached / unchecked / uncached / unknown, in place. One batched call per service that can answer (TorBox's checkcached); a
    service that cannot (AllDebrid: no availability call in this app's client) leaves its rows `unchecked`. A failed call leaves them `unknown`."""
    hashes = [str(i.get('torrent_hash') or '').lower() for i in items if i.get('torrent_hash')]
    for item in items:
        item['cache'] = UNCHECKED if pool else UNKNOWN
        item['cache_service'] = ''
    answered = False
    for service in pool:
        try:
            client = getattr(service.make(), 'client', None)
            ask = getattr(client, 'cached', None)
            if ask is None:
                continue
            hit = ask(hashes)
        except Exception as error:
            line(log, 'check service=%s outcome=error:%s' % (_word(service.name), type(error).__name__))
            for item in items:
                if item['cache'] == UNCHECKED:
                    item['cache'] = UNKNOWN
            continue
        answered = True
        for item in items:
            key = str(item.get('torrent_hash') or '').lower()
            if item['cache'] == CACHED:
                continue
            item['cache'], item['cache_service'] = (CACHED, service.name) if hit.get(key) else (UNCACHED, '')
    counts = {}
    for item in items:
        counts[item['cache']] = counts.get(item['cache'], 0) + 1
    line(log, 'check services=%d asked=%s %s' % (len(pool), 'yes' if answered else 'no', ' '.join('%s=%d' % kv for kv in sorted(counts.items())) or 'rows=0'))
    return items


def rank_key(item):
    """Smaller sorts first: cached, then resolution, then size (a bitrate proxy, capped), then audio and HDR, then seeders."""
    name = str(item.get('name') or '')
    order = {CACHED: 0, UNCHECKED: 1, UNKNOWN: 2, UNCACHED: 3}
    return (order.get(item.get('cache'), 2), -RESOLUTION.get(item.get('quality'), 0), -min(size_gb(item), SIZE_CAP_GB),
            -(1 if AUDIO.search(name) else 0) - (1 if HDR.search(name) else 0), -(item.get('seeders') or 0))


def rank(items):
    return sorted(items, key=rank_key)


def describe(item):
    return {'provider': item.get('site') or item.get('provider'), 'quality': item.get('quality'), 'size': size_gb(item),
            'debrid': item.get('cache_service'), 'source': (item.get('cache') or UNKNOWN).upper()}


def resolve(ranked, request, token, resolve_fn, cancel=None, clock=time.monotonic, log=None):
    """Try the best rows in order. Rows known uncached are not started in Phase 1. -> Result."""
    import pick_trace
    import source_contract
    cancel = cancel or (lambda: False)
    tried = 0
    skipped = 0
    for item in ranked:
        if cancel():
            return Result(CANCELED)
        if item.get('cache') == UNCACHED:
            skipped += 1
            continue
        if tried >= MAX_TRIES:
            break
        tried += 1
        limit = CACHED_SECONDS if item.get('cache') == CACHED else UNCHECKED_SECONDS
        started = clock()
        try:
            url = resolve_fn(item, request, token, cancel=cancel, timeout=limit)
            error = None if url else RuntimeError('no link')
        except Exception as caught:
            url, error = '', caught
        took = clock() - started
        name = 'resolved' if not error else ('no_link' if str(error) == 'no link' else pick_trace.outcome_name(error))
        pick_trace.attempt(describe(item), name, took, route='own', log=(lambda text: line(log, text.replace('Kodi iOS pick: ', '', 1))))
        if not error:
            return Result(PLAY, url=url, item=item)
        if source_contract.classify(error) == source_contract.CANCELED:
            return Result(CANCELED)
    if tried == 0 and skipped:
        return Result(NONE, why='only_uncached')
    return Result(FAILED, why='tries=%d' % tried)


def run(request, search_fn, pool, token, resolve_fn, cancel=None, clock=time.monotonic, log=None):
    """The whole movie pipeline. `pool` is debrid_pick.services(...): empty means nobody is signed in."""
    started = clock()
    if not pool:
        line(log, 'play result=no_service')
        return Result(NO_SERVICE)
    found, _ = find(request, search_fn, cancel=cancel, log=log)
    if not found:
        line(log, 'play result=none why=no_sources took=%.1fs' % (clock() - started))
        return Result(NONE, why='no_sources')
    ranked = rank(check(found, pool, log=log))
    line(log, 'rank top=%s' % ' | '.join('%s %s %.1fGB' % (i.get('cache'), i.get('quality'), size_gb(i)) for i in ranked[:3]))
    result = resolve(ranked, request, token, resolve_fn, cancel=cancel, clock=clock, log=log)
    line(log, 'play result=%s took=%.1fs%s' % (result.kind, clock() - started, ' why=' + result.why if result.why else ''))
    return result
