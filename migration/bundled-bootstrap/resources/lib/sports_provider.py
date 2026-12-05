"""The one door the Sports pages use to reach sports data (DEC-057).

Pages call get() and play(); they never talk to an add-on. get() returns a provider with the methods listed in sports_model.py.
Real data only: with no setting, get() is the real provider (ESPN's public scoreboard feed, sports_espn.py); when nothing answers, every call raises
SportsUnavailable and the pages say "Can't load ... right now" (the sample games must never reach a phone as if they were real).
For building and looking at pages in the desktop Kodi rig and in tests, set KODI_IOS_SPORTS=sample (the approved boards' sample
data), =quiet (nothing live: the grey Live Now tile) or =down (every call fails).
"""
import os
import time

import sports_model

_provider = [None]
_real = [None]


def get():
    """The provider with the owner's league filter applied (sports_filter, board B of the Sports redesign)."""
    import sports_filter
    return sports_filter.wrap(_get())


def _get():
    mode = os.environ.get('KODI_IOS_SPORTS', '')
    if mode == 'down':
        return sports_model.Sample(fail=True)
    if mode == 'events':
        return sports_model.Sample(offset=sports_model.device_offset(), events=True)
    if mode == 'quiet':
        return sports_model.Sample(offset=sports_model.device_offset(), quiet=True)
    if mode == 'sample':
        if _provider[0] is None:
            _provider[0] = sports_model.Sample(offset=sports_model.device_offset())
        return _provider[0]
    return real()


def _snapshot_path():
    """Where the last ESPN answer is kept on the phone (None outside Kodi): pages draw it at once after a restart while the new answer loads."""
    try:
        import xbmcvfs
        return os.path.join(xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap'), 'sports-snapshot.json')
    except Exception:
        return None


CREW_AND_LOOP = False   # TEST: Crew and the Loop are not asked for a game's sources (code stays until the test is judged, then it is removed)


def real():
    """The phone's provider (owner, 2026-11-20): ESPN for every game, league, time and score; Crew only for the sources of the game whose page is
    open (sports_hybrid.py). KODI_IOS_SPORTS=espn is the same provider without Crew at all."""
    if _real[0] is None:
        import sports_espn
        espn = sports_espn.EspnProvider(snapshot_path=_snapshot_path())
        if os.environ.get('KODI_IOS_SPORTS', '') == 'espn':
            _real[0] = espn
        else:
            import sports_hybrid
            espn.ttl = sports_hybrid.TTL
            hybrid = sports_hybrid.HybridProvider(espn, crew_sources)
            hybrid.use_crew = CREW_AND_LOOP   # test build (owner, 2026-12-05): only our own scrapers feed Sports; if it holds, Crew and Loop are deleted
            if CREW_AND_LOOP and os.environ.get('KODI_IOS_SPORTS_LOOP', '') != 'off':   # The Loop's sources are asked for with Crew's (owner, 2026-11-29: more sources the better)
                hybrid.extra_sources = lambda game: loop_sources(game, report=lambda done, total: hybrid.report(game.get('id'), done, total))
            import own_sources
            if own_sources.enabled():       # off unless KODIIOS_OWN_SOURCES=1 (docs/SCRAPERS.md): our own scrapers, asked with Crew's and the Loop's
                hybrid.own_sources = own_sources.sources_for_game
            _real[0] = hybrid
    return _real[0]


_scans = [0]
SEARCH_SECONDS = 150   # the longest one game's source search keeps reading what Crew's collector publishes


def _scan_state(jet):
    """(finished, published_at) of the Crew collector's answer. (True, 0) when it cannot be read (outside Kodi): there is then nothing to wait for."""
    import json
    import sports_jet
    try:
        data = json.loads(jet._home().getProperty(sports_jet.DATA) or 'null')
    except Exception:
        return True, 0
    if not isinstance(data, dict):
        return False, 0
    return bool(data.get('done')), data.get('at', 0)


REUSE_WALK = 180   # seconds a finished walk of Crew's menus answers a new search for a game it did not list (a game that is not there is not there a minute later)


def walk_reusable(jet, league, now=time.time, window=REUSE_WALK):
    """True when Crew's menus were walked to the end less than `window` seconds ago, for this game's league (or every league): a new search then only reads
    that answer and does not start another walk. Owner, build 646 logs: every search, the prefetch's included, started a full walk (15-70 s of Crew's plugin
    parsing pages while the phone drew the page)."""
    import json
    import sports_jet
    try:
        data = json.loads(jet._home().getProperty(sports_jet.DATA) or 'null')
    except Exception:
        return False
    if not isinstance(data, dict) or not data.get('done'):
        return False
    walked = str(data.get('league') or '')
    return 0 <= now() - float(data.get('at') or 0) < window and walked in ('', str(league or ''))


def _match(game, listings):
    """The sources of the ONE current listing that is this game (sports_match.unique_match), else []. Two different matching listings (a doubleheader) or a game
    ESPN says is over match nothing: the closest one is never guessed. A game record without ESPN's state and start is judged by teams and time only, as before."""
    import source_contract
    import sports_match
    try:
        return sports_match.unique_match(game, listings, strict=False)['sources']
    except source_contract.Outcome:
        return []


def crew_sources(game, sleep=time.sleep, clock=time.monotonic, fresh=False):
    """The sources Crew has for this one game (its page asked). Crew's collector runs only now; a list never starts it. Matching is by league,
    start and team names (sports_merge.same_game). The collector publishes as it walks Crew's menus (a minute or two on a phone), so this keeps
    reading what it has published until the game turns up, the collector finishes or SEARCH_SECONDS pass (it used to read once, so a source found
    a minute later was never seen). No match is an empty list, not an error."""
    import sports_jet
    import sports_merge
    jet = sports_jet.JetProvider(remote=True, crew_only=True)
    home = None
    try:
        import sports_crew_patch
        import xbmcgui
        sports_crew_patch.ensure(sports_jet.log)
        home = xbmcgui.Window(10000)
        home.setProperty('KodiIOS.SportsCrewOnlyLeague', str(game.get('league') or ''))   # read only this game's league menu in Crew
        _scans[0] += 1
        sports_crew_patch.mark(home, SEARCH_SECONDS + 30)   # Crew's own menus then see their add-on as the container, and draw no dialog
    except Exception:
        home = None
    try:
        began, asked = clock(), time.time()
        if not fresh and walk_reusable(jet, game.get('league')):   # the walk that just ended did not list it: say so now ("Check now" asks again: fresh)
            try:
                found = _match(game, list(jet.live_games()) + list(jet.upcoming_games()))
                if found:
                    return found
            except sm_unavailable():
                pass
            return []
        for attempt in (0, 1):
            jet.refresh()
            while True:
                try:
                    games = list(jet.live_games()) + list(jet.upcoming_games())
                except sm_unavailable():
                    games = []
                found = _match(game, games)
                if found:
                    return found
                finished, at = _scan_state(jet)
                if finished or clock() - began > SEARCH_SECONDS:
                    break
                sleep(1)
            if not finished or at >= asked - 1:
                return []     # the collector walked Crew for this request and the game is not there
            # The answer was published before this request began: one more pass starts a fresh walk.
        return []
    finally:
        if home is not None:
            _scans[0] -= 1
            if _scans[0] <= 0:   # another game's search may still be reading
                home.clearProperty('KodiIOS.SportsCrewOnlyLeague')


LOOP_SECONDS = 45     # the longest The Loop's providers are asked for one game when The Crew had nothing
LOOP_PROVIDERS = 6    # at most this many of its providers, best first (sports_loop_routes.PRIORITY), two at a time


def _log(text):
    try:
        import xbmc
        xbmc.log('Kodi iOS Sports: ' + text, xbmc.LOGINFO)
    except ImportError:
        pass


_LISTINGS = {}      # Loop route -> (when, entries): its menus and each provider's list of games, shared by every game page
LISTING_TTL = 120   # seconds a Loop listing answers again without asking the Loop (owner, build 846: the first game took over two minutes, each visit asked everything again)


def cached_listing(read, clock=time.monotonic, ttl=LISTING_TTL, store=None):
    """`read(path)` that answers a path it read in the last `ttl` seconds from memory. A failed read is never kept."""
    kept = _LISTINGS if store is None else store

    def get(path):
        hit = kept.get(path)
        now = clock()
        if hit and now - hit[0] < ttl:
            return hit[1]
        entries = read(path)
        kept[path] = (now, entries)
        return entries
    return get


def loop_sources(game, discover=None, clock=time.monotonic, budget=LOOP_SECONDS, providers=LOOP_PROVIDERS, report=None):
    """The sources The Loop has for this one game: its providers (sports_loop_routes) are listed two at a time, best first, for at most `budget` seconds; each listing that has the
    game gives its streams, which are merged and matched like Crew's. [] when the add-on is not there or nothing matches. Never raises."""
    import threading
    import sports_jet
    import sports_merge
    if discover is None:
        import sports_loop_routes
        import sports_crew_routes
        if not sports_jet._folder('plugin.video.the-loop'):
            return []
        read = cached_listing(sports_crew_routes._listing)   # the same listing as Crew's (its busy dialog is hidden), remembered for two minutes
        discover = lambda **kw: sports_loop_routes.discover(read=read, **kw)
    # Finding the providers lists the Loop's menus, which can take a minute the first time: it counts against the same budget, and what it reads is kept for the next game.
    found = {}

    def look():
        try:
            found['workers'] = list(discover(schedule=[game]))[:providers]
        except Exception as error:
            found['error'] = error
    began = clock()
    looker = threading.Thread(target=look, daemon=True)
    looker.start()
    while looker.is_alive() and clock() - began < budget:
        time.sleep(0.2)
    if 'error' in found:
        raise found['error']
    if 'workers' not in found:
        _log('loop: finding its providers took longer than %d s; they are read again next time' % budget)
        return []
    workers = found['workers']
    finished = [0]
    say = report or (lambda done, total: None)   # (providers done, providers asked): the game page's "Searched n of N"
    say(0, len(workers))
    records, lock = [], threading.Lock()
    stop = threading.Event()
    gate = threading.Semaphore(2)

    def work(worker):
        with gate:
            if stop.is_set() or not _page_open():
                return
            try:
                items = worker.get_items() or []
            except Exception as error:
                _log('loop: %s failed (%s)' % (getattr(worker, 'name', '?'), type(error).__name__))
                with lock:
                    finished[0] += 1
                    say(finished[0], len(workers))
                return
            found = []
            for item in items:
                try:
                    found += sports_jet.records(item, worker.name, int(time.time()))
                except Exception:
                    continue
            with lock:
                if found:
                    records.extend(found)
                finished[0] += 1
                say(finished[0], len(workers))

    threads = [threading.Thread(target=work, args=(w,), daemon=True) for w in workers]
    for t in threads:
        t.start()
    while any(t.is_alive() for t in threads) and clock() - began < budget and _page_open():
        time.sleep(0.2)
    stop.set()
    say(len(workers), len(workers))   # the budget is spent: nothing is left to wait for
    with lock:
        every = list(records)
    matched = _match(game, sports_merge.merge(every, ()))
    _log('loop: %d provider(s) asked, %d stream(s) found, %d matched this game' % (len(workers), len(every), len(matched or [])))
    return matched


def _page_open():
    """True while a Sports page is open (sports_presence); always True where there is no Kodi (the host tests)."""
    try:
        import xbmcgui
        import sports_presence
        return sports_presence.is_open(xbmcgui.Window(10000))
    except Exception:
        return True


def sm_unavailable():
    return sports_model.SportsUnavailable


def reset():
    """Forget the cached provider (tests)."""
    _provider[0] = None
    _real[0] = None


def play(source, log=lambda message: None, launch=None):
    """Play a source at once (what a tap on a source line does). The sample provider only logs; the real one hands source['play'] to
    Kodi's player."""
    log('sports: play %s from %s (%s, %s)' % (source.get('id'), source.get('addon'), source.get('quality'), source.get('language')))
    if os.environ.get('KODI_IOS_SPORTS', '') in ('', 'jet') and str(source.get('play') or '').startswith('{'):
        import sports_jet
        return sports_jet.play_request(source, log, launch=launch) if launch is not None else sports_jet.play_request(source, log)
    return source.get('play')
