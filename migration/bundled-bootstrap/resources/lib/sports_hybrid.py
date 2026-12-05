"""The Sports provider on the phone (owner, 2026-11-20): ESPN supplies every list, start time, score, clock and league (UFC, F1, golf and the
rest), and Crew is asked only for the sources of the one game whose page is open. Movies and TV use Crew the same way, for backup sources.

Crew's collector runs as a script (sports_jet_run) and fills a Home property; it is never started by a list any more, so the lists load at once
and nothing overlaps them. A search runs on a thread: request_game returns a token, searching_game says whether it is still looking, and
game_search_failed says whether Crew could not answer (the page then says so in plain words). Sources found for a game stay with it for the
rest of the session; a game with no source found is simply "None yet" (not an error).
"""
import json
import threading
import time
import uuid

import sports_model as sm

FOUND_KEY = 'KodiIOS.SportsFound'   # Home window property: sources found for games, shared by every Kodi script (the prefetch service, each game page)
FOUND_TTL = 30 * 60                  # seconds a found source list is trusted; Crew re-resolves the link when it is played anyway
FOUND_MAX = 12                       # games kept in the shared list


def window_store():
    """(read, write) of the shared found-sources text on the Home window; (None, None) outside Kodi."""
    try:
        import xbmcgui
        home = xbmcgui.Window(10000)
        return (lambda: home.getProperty(FOUND_KEY)), (lambda text: home.setProperty(FOUND_KEY, text))
    except Exception:
        return None, None


TTL = 8   # seconds an ESPN answer is reused: scores and clocks must be live (the pages ask every few seconds while a game is live)


def log(text):
    try:
        import xbmc
        xbmc.log('Kodi iOS Sports: ' + text, xbmc.LOGINFO)
    except ImportError:
        pass


class HybridProvider:
    """The contract the pages use (sports_model.py), backed by ESPN for the games and by `crew_sources(game)` for sources."""

    def __init__(self, espn, crew_sources, clock=time.time, store=None, extra_sources=None, own_sources=None):
        self.espn, self.crew_sources, self.clock = espn, crew_sources, clock
        self.extra_sources = extra_sources   # more sources for the same game (The Loop's), asked at the same time as Crew's and added as they arrive
        self.use_crew = True                 # False: Crew is not asked at all and the search is over when our own scrapers are (test build, owner 2026-12-05)
        self.own_sources = own_sources       # our own scrapers (own_sources.py, off unless KODIIOS_OWN_SOURCES): asked at the same time as the others, their sources join as they arrive
        self.asked_own = set()
        self.read, self.write = store if store is not None else window_store()
        self.shared_at = {}   # game id -> when the shared list that gave its sources was published
        self.lock = threading.Lock()
        self.found = {}      # game id -> sources Crew gave for it
        self.searches = {}   # token -> {'game', 'state': 'searching' | 'done' | 'error'}
        self.asked_extra = set()   # game ids The Loop was already asked for (once per game until Kodi restarts)
        self.extra_progress = {}   # game id -> (providers done, providers asked) of The Loop's search
        self.crew_done = set()     # game ids whose Crew search has finished

    # -- games and leagues: ESPN only
    def refresh(self, block=False):
        code = getattr(getattr(self.espn.refresh, '__func__', self.espn.refresh), '__code__', None)
        if code is not None and 'block' in code.co_varnames[:code.co_argcount]:
            self.espn.refresh(block=block)
        else:   # a provider without the block argument (tests, the sample)
            self.espn.refresh()

    def has_answer(self):
        return bool(getattr(self.espn, 'has_answer', lambda: False)())

    def remembered(self):
        return bool(getattr(self.espn, 'remembered', lambda: False)())

    def live_games(self, league=None):
        return self._with(self.espn.live_games(league))

    def upcoming_games(self, league=None):
        return self._with(self.espn.upcoming_games(league))

    def leagues(self):
        return self.espn.leagues()

    def overview(self):
        return self.espn.overview()

    def game(self, gid):
        game = self.espn.game(gid)
        return self._with([game])[0] if game else None

    def _adopt(self):
        """Sources another script found (the service's prefetch finds them before anyone opens the page) join this one's. Owner, build 618: a live game's
        page said "Searching for sources" for a minute although the prefetch had found them; each Kodi script has its own provider and saw nothing."""
        if not self.read:
            return
        try:
            shared = json.loads(self.read() or '{}')
        except (ValueError, TypeError):
            return
        now = self.clock()
        for gid, entry in (shared if isinstance(shared, dict) else {}).items():
            try:
                if now - float(entry.get('at') or 0) <= FOUND_TTL and entry.get('sources') and gid not in self.found:
                    self.found[gid] = list(entry['sources'])
            except (AttributeError, TypeError, ValueError):
                continue

    def _publish(self, game_id, sources):
        """Leave a game's sources where every Kodi script can read them (newest FOUND_MAX games)."""
        if not self.write:
            return
        try:
            try:
                shared = json.loads(self.read() or '{}') if self.read else {}
            except (ValueError, TypeError):
                shared = {}
            shared = shared if isinstance(shared, dict) else {}
            now = self.clock()
            shared[game_id] = {'at': now, 'sources': sources}
            keep = sorted(shared, key=lambda g: -float((shared[g] or {}).get('at') or 0))[:FOUND_MAX]
            self.write(json.dumps({g: shared[g] for g in keep if now - float((shared[g] or {}).get('at') or 0) <= FOUND_TTL}, separators=(',', ':')))
        except Exception:
            pass

    def _with(self, games):
        with self.lock:
            self._adopt()
            return [dict(g, sources=list(self.found.get(g['id'], []))) for g in games if g]

    def report(self, game_id, done, total):
        """The Loop's search says how many of its providers it has finished (sports_provider.loop_sources)."""
        with self.lock:
            self.extra_progress[game_id] = (done, total)

    def search_progress(self, game_id):
        """(done, total) of the search for one game's sources: Crew counts as one, each Loop provider as one. None when there is nothing to say."""
        with self.lock:
            done_extra, total_extra = self.extra_progress.get(game_id, (0, 0))
            crew = 1 if game_id in self.crew_done else 0
            asked = game_id in self.asked_extra and bool(self.extra_sources)
        total = 1 + (total_extra if asked else 0)
        done = crew + (done_extra if asked else 0)
        if total <= 1 and crew:
            return None
        return (min(done, total), total)

    # -- sources: Crew, asked for one game at a time
    def request_game(self, game_id, fresh=False):
        game = self.espn.game(game_id)
        if game is None:
            raise sm.SportsUnavailable('this game is no longer listed')
        token = uuid.uuid4().hex
        with self.lock:
            self._adopt()
            known = bool(self.found.get(game_id))
            if known:
                self.crew_done.add(game_id)
            self.searches[token] = {'game': game_id, 'state': 'done' if known else 'searching'}   # sources already found for it: nothing to look for
        if known:   # Crew's sources are already there (the service's prefetch found them): The Loop's still join them, once per game
            if self.extra_sources:
                with self.lock:
                    first = game_id not in self.asked_extra
                    self.asked_extra.add(game_id)
                if first:
                    def more_only():
                        try:
                            with self.lock:
                                have = list(self.found.get(game_id) or [])
                            extra = list(self.extra_sources(game) or [])
                            with self.lock:
                                seen = {x.get('id') for x in self.found.get(game_id, [])}
                                joined = list(self.found.get(game_id, [])) + [x for x in extra if x.get('id') not in seen]
                                self.found[game_id] = joined or have
                            if extra:
                                self._publish(game_id, self.found[game_id])
                        except Exception as error:
                            log('sources for %s (extra): %s' % (game_id, type(error).__name__))
                    try:
                        threading.Thread(target=more_only, daemon=True).start()
                    except RuntimeError:
                        with self.lock:self.asked_extra.discard(game_id)
                        log('sources for %s: extra worker unavailable; cached sources kept' % game_id)
            self._ask_own(game_id, game)
            return token
        with self.lock:
            self.asked_extra.add(game_id)

        outcome = {'left': 1, 'ok': False}   # the search is over when Crew's is; The Loop's slower providers add their sources later (owner, build 846: "stuck on Checking")

        parts = {'crew': [], 'extra': [], 'own': []}

        def add(kind, sources):
            """Join these sources to the game's: Crew's first, then The Loop's whenever they arrive; left for every script."""
            with self.lock:
                parts[kind] = list(sources)
                have, seen = [], set()
                for x in parts['crew'] + parts['extra'] + parts['own']:
                    if x.get('id') not in seen:
                        seen.add(x.get('id'))
                        have.append(x)
                if have:
                    self.found[game_id] = have
                    search = self.searches.get(token)
                    if search and search['state'] == 'error':     # Crew gave up first but The Loop found sources: the page must not say the search failed
                        search['state'] = 'done'
            if sources:
                self._publish(game_id, have)

        def finish(ok):
            with self.lock:
                outcome['left'] -= 1
                outcome['ok'] = outcome['ok'] or ok
                last = outcome['left'] <= 0
                if last and token in self.searches:
                    self.searches[token]['state'] = 'done' if (outcome['ok'] or self.found.get(game_id)) else 'error'

        def one(ask, label):
            ok = False
            try:
                add(label, list(ask() or []))
                ok = True
            except Exception as error:   # Crew not open, a scan that never answered: the page says so (only when nothing else found any)
                log('sources for %s (%s): %s' % (game_id, label, type(error).__name__))
            if label == ('crew' if self.use_crew else 'own'):
                with self.lock:
                    self.crew_done.add(game_id)
                finish(ok)

        def crew():
            return self.crew_sources(game, fresh=True) if fresh else self.crew_sources(game)

        work = lambda: one(crew, 'crew')
        if self.use_crew:
            try:
                threading.Thread(target=work, daemon=True).start()
            except RuntimeError:
                finish(False)
                with self.lock:self.asked_extra.discard(game_id)
                log('sources for %s: Crew worker unavailable; search can be retried' % game_id)
                return token
        elif not self.own_sources:
            finish(False)
            return token
        if self.extra_sources:
            try:
                threading.Thread(target=one, args=(lambda: self.extra_sources(game), 'extra'), daemon=True).start()
            except RuntimeError:
                with self.lock:self.asked_extra.discard(game_id)
                log('sources for %s: extra worker unavailable; Crew search continues' % game_id)
        if self.own_sources:
            with self.lock:
                first = game_id not in self.asked_own
                self.asked_own.add(game_id)
            if first:
                try:
                    threading.Thread(target=one, args=(lambda: self.own_sources(game, emit=lambda found: add('own', found)), 'own'), daemon=True).start()
                except RuntimeError:
                    with self.lock:self.asked_own.discard(game_id)
                    log('sources for %s: own worker unavailable' % game_id)
                    if not self.use_crew:finish(False)
            elif not self.use_crew:finish(True)   # already asked for this game: nothing more to wait for
        return token

    def _ask_own(self, game_id, game):
        """Our own scrapers' sources join a game whose Crew sources were already found (once per game until Kodi restarts). Never raises; a failure is a log line."""
        if not self.own_sources:
            return
        with self.lock:
            if game_id in self.asked_own:
                return
            self.asked_own.add(game_id)

        def merge(own):
            with self.lock:
                seen = {x.get('id') for x in self.found.get(game_id, [])}
                self.found[game_id] = list(self.found.get(game_id, [])) + [x for x in own if x.get('id') not in seen]
                joined = self.found[game_id]
            self._publish(game_id, joined)

        def late():
            try:
                merge(list(self.own_sources(game, emit=merge) or []))
            except Exception as error:
                log('sources for %s (own): %s' % (game_id, type(error).__name__))
        try:
            threading.Thread(target=late, daemon=True).start()
        except RuntimeError:
            with self.lock:self.asked_own.discard(game_id)

    def searching_game(self, game_id, token):
        with self.lock:
            search = self.searches.get(token)
        return bool(search and search['game'] == game_id and search['state'] == 'searching')

    def game_search_failed(self, token):
        with self.lock:
            search = self.searches.get(token)
        return bool(search and search['state'] == 'error')

    def cancel_game_search(self, token):
        with self.lock:
            self.searches.pop(token, None)
