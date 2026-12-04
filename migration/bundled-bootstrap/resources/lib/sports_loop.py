"""Sports: The Loop's provider (DEC-055, DEC-057), step 1: find out what its menus really contain.

The Loop's code is not part of this project, and its listings must not be guessed. Until its adapter is written from real data, the
provider below answers "no source" (the pages say "Can't load ... right now") and, once a day at most, lists the add-ons' MENU FOLDERS
through Kodi (Files.GetDirectory; folders only: no item is opened, played or resolved). The tree goes to
special://profile/addon_data/service.kodi.ios.bootstrap/sports-discovery.json and the first lines to kodi.log ("Kodi iOS Sports discovery:"),
bounded in depth, items and time. The owner's log then shows what to parse.

An adapter turns an add-on's items into the records sports_merge.merge() combines; it is added here once the tree is known.
"""
import json
import os
import sqlite3
import threading
import time

import sports_model

PLUGINS = ('plugin.video.the-loop', 'plugin.video.loopguide', 'plugin.video.looptv')
# Owner log f8d75848 (build 548): walking The Crew's sports menu ended the app (it started again 4 s later), and because the walk never finished it was
# tried again 45 s after every start. The Crew is not walked until a cause is known (CAREFUL: add it back to PLUGINS only with the guard below).
HELD_BACK = ('plugin.video.thecrew',)
# Owner log c22859a4 (build 548): The Loop failed ("Invalid params") when its files were unzipped straight into the add-ons folder — not a
# real Kodi install, so it had no repository origin. Installed the proper way (repository.loop, Addons.InstallAddon: see `ensure_installed`
# below), The Loop's own menu lists real sport links in the desktop rig (owner approved fetching as Kodi, 2026-11-16). The Crew still ended
# the app on its own walk and stays held back until that is understood (ISSUE-357); its guard (below) still protects every add-on walked here.
WALK = False  # superseded by on-demand native route catalog; retain helpers for explicit diagnostics
REPO = 'repository.loop'
INSTALLED = ('plugin.video.the-loop',)   # if this is in, Kodi fetched LoopTV/LoopGuide/JetExtractors as its declared dependencies too
BUSY_CARDS = ('progressdialog', 'extendedprogressdialog', 'busydialognocancel', 'busydialog')   # not the Yes/No and OK prompts: those are answered here and say nothing about a download
NO_CARD_AFTER = 25   # seconds after Yes with no card at all (Kodi ignores the request while it reads the repositories: rig, 2026-12-04) before asking again
QUIET_AFTER = 4   # seconds with none of Kodi's cards showing, after one was, before an attempt counts as over
INSTALL_TRIES = 3
INSTALL_WAIT = 150   # seconds one attempt may take (the repository answers, then the add-on and what it needs download)
INSTALL_PAUSE = 25   # seconds between two attempts
# Where the walk starts when the add-on's front page is not sports: The Crew's sports menu ("Bluehat", owner decision 2026-11-15:
# The Crew and The Loop are the two main sports providers).
START = {'plugin.video.thecrew': 'plugin://plugin.video.thecrew/?action=bluehat'}
DEPTH, NODES, SECONDS, LOG_LINES = 3, 60, 25, 120
SAMPLES = 8                          # playable items recorded per folder (the folder's `items` says how many there are)
EVERY = 12 * 3600                     # seconds between two discoveries
FOLDER = 'special://profile/addon_data/service.kodi.ios.bootstrap/'
OUT = 'sports-discovery.json'
GUARD = 'sports-discovery-guard.json'
PROPERTIES = ['title', 'plot', 'thumbnail', 'file', 'genre', 'runtime']


def _short(text, n=160):
    text = str(text or '').replace('\n', ' ').strip()
    return text if len(text) <= n else text[:n] + ' [cut]'


def kodi_rpc(xbmc):
    """A function (method, params) -> result over Kodi's JSON-RPC (raises ValueError on an error answer)."""
    def call(method, params=None):
        answer = json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params or {}})))
        if answer.get('error'):
            raise ValueError(str((answer['error'] or {}).get('message') or 'JSON-RPC error'))
        return answer.get('result') or {}
    return call


def walk(rpc, root, clock=time.monotonic, depth=DEPTH, nodes=NODES, seconds=SECONDS, note=None):
    """The menu tree of one add-on as a flat list of {'depth','path','label','folder','plot','items'}; folders are listed and
    descended (breadth first), playable items are only recorded. Stops at `nodes` entries or `seconds`. Raises nothing for a
    folder that fails: the failure is recorded on it."""
    deadline = clock() + seconds
    out, queue = [], [(root, 0, '')]
    while queue and len(out) < nodes and clock() < deadline:
        path, level, label = queue.pop(0)
        began = clock()
        try:
            listing = rpc('Files.GetDirectory', {'directory': path, 'media': 'files', 'properties': PROPERTIES,
                                                'limits': {'start': 0, 'end': nodes}}).get('files') or []
            error = ''
        except Exception as exc:
            listing, error = [], '%s: %s' % (type(exc).__name__, _short(exc, 100))
        if note:   # one line per folder as it answers: a log exported while the walk runs, or after it was cut short, still shows how far it got
            try:
                note('%s%s %d items in %.1f s%s' % ('  ' * level, _short(label or path, 60), len(listing), clock() - began, ' | ' + error if error else ''))
            except Exception:
                pass
        entry = {'depth': level, 'path': _short(path), 'label': _short(label, 80), 'folder': True, 'items': len(listing), 'plot': '', 'error': error}
        out.append(entry)
        shown = 0
        for item in listing:
            folder = item.get('filetype') == 'directory'
            if folder and level + 1 < depth:
                queue.append((item.get('file') or '', level + 1, item.get('label') or item.get('title') or ''))
                continue
            if not folder:
                shown += 1
            if (folder or shown <= SAMPLES) and len(out) < nodes:   # a flood of items must not use up the room folders need
                out.append({'depth': level + 1, 'path': _short(item.get('file')), 'label': _short(item.get('label') or item.get('title'), 80),
                            'folder': folder, 'items': 0, 'plot': _short(item.get('plot'), 80), 'error': ''})
    return out


def discover(rpc, clock=time.monotonic, now=time.time, progress=None, build='', note=None, guard=None):
    """{'time', 'build', 'plugins': {id: {'nodes': [...]}}} for the Loop add-ons that answer; an add-on that is missing says so.
    progress(result) is called after each add-on, so an early log export already shows the ones that finished."""
    result = {'time': int(now()), 'build': build, 'plugins': {}}
    for plugin in PLUGINS:
        if guard and guard.skip(plugin):
            result['plugins'][plugin] = {'nodes': [], 'error': 'skipped: it ended the app on an earlier walk'}
            if note:
                note('skipping %s: it ended the app on an earlier walk' % plugin)
            continue
        if note:
            note('walking %s' % plugin)
        if guard:
            guard.begin(plugin)
        try:
            result['plugins'][plugin] = {'nodes': walk(rpc, START.get(plugin) or 'plugin://%s/' % plugin, clock=clock,
                                                       note=(lambda line, plugin=plugin: note('%s %s' % (plugin.split('.')[-1], line))) if note else None)}
        except Exception as exc:   # nothing here may stop the page
            result['plugins'][plugin] = {'nodes': [], 'error': '%s: %s' % (type(exc).__name__, _short(exc, 100))}
        if guard:
            guard.end(plugin)
        if progress:
            try:
                progress(plugin, {'plugins': {plugin: result['plugins'][plugin]}})
            except Exception:
                pass
    return result


FAMILY = ('script.module.pytz', 'script.module.tzdata', 'script.module.backports.zoneinfo', 'script.module.tzlocal', 'script.module.defusedxml',
          'script.module.pyamf', 'script.module.go', 'script.module.pyjsparser', 'script.module.jetextractors', 'plugin.video.jetproxy',
          'plugin.video.dailymotion_com', 'plugin.video.looptv', 'plugin.video.loopguide', 'plugin.video.the-loop')
ORIGIN_OF = ('plugin.video.the-loop', 'plugin.video.looptv', 'plugin.video.loopguide', 'plugin.video.jetproxy', 'script.module.jetextractors')


def stamp_origin(database, ids=ORIGIN_OF, origin=REPO):
    """Owner decision 2026-12-04: The Loop family ships inside the app. Desktop rig: dropped in and enabled, The Loop still refuses to run
    ("script aborted", directory "Invalid params") until its row in Kodi's Addons33.db names a repository as its origin (empty origin = refused);
    with origin repository.loop it lists its menu at once, also while Kodi is running. Rig, second finding: The Loop's own service shows an
    "installed by an unofficial repository" box when it starts with an empty origin, so the origin goes in BEFORE the add-ons are switched on:
    a missing row is created (switched off), an existing one is corrected. Returns how many rows were written."""
    try:
        with sqlite3.connect(database, timeout=20) as db:
            made = 0
            for id in ids:
                made += db.execute("INSERT OR IGNORE INTO installed (addonID, enabled, installDate, origin) VALUES (?, 0, datetime('now'), ?)",
                                   (id, origin)).rowcount
            marks = ','.join('?' * len(ids))
            return made + db.execute("UPDATE installed SET origin=? WHERE addonID IN (%s) AND origin<>?" % marks, (origin,) + tuple(ids) + (origin,)).rowcount
    except sqlite3.Error:
        return 0


def ensure_bundled(xbmc, xbmcvfs, log):
    """The bundled Loop family: write the origin first (Kodi gives an app add-on its built-in "system" origin, and The Loop shows an "unofficial
    repository" box and refuses to run with anything but a repository's), then switch on what is still off (add-ons found in the app are
    disabled until asked). Nothing is downloaded and no box is shown. True when The Loop is in the app and was left enabled."""
    def rpc(method, params):
        return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))
    try:
        if rpc('Addons.GetAddonDetails', {'addonid': INSTALLED[0], 'properties': ['enabled']}).get('error'):
            return False   # not in this app: the repository route (ensure_installed) is the only one left
        changed = stamp_origin(xbmcvfs.translatePath('special://database/Addons33.db'))   # before switching anything on (see stamp_origin)
        if changed:
            log('bundled: origin %s written for %d add-ons' % (REPO, changed))
        for id in FAMILY:   # dependencies first: a plugin enabled before its modules would be refused
            found = rpc('Addons.GetAddonDetails', {'addonid': id, 'properties': ['enabled']})
            if found.get('error') or found['result']['addon']['enabled']:
                continue
            answer = rpc('Addons.SetAddonEnabled', {'addonid': id, 'enabled': True})
            log('bundled: %s %s' % (id, answer.get('result') or answer.get('error')))
        return not rpc('Addons.GetAddonDetails', {'addonid': INSTALLED[0], 'properties': ['enabled']}).get('error')
    except Exception as exc:
        log('bundled: skipped (%s)' % type(exc).__name__)
        return False


def ensure_installed(xbmc, log, sleep=None, wait_seconds=INSTALL_WAIT, between=INSTALL_PAUSE, tries=INSTALL_TRIES):
    """Ask Kodi's own installer for The Loop from its real repository (never unzip files in place: that has no origin and The Loop
    refuses to run, ISSUE-357 follow-up). Installs once; the dependency graph (LoopTV, Loop Guide, JetExtractors) comes with it.

    Kodi 21.3 has no JSON-RPC install method (owner logs a29d000e and 983388ce: `Addons.InstallAddon` answered "Method not found." three times, so the Loop
    was never installed on a fresh phone: ISSUE-595). The only installer is the InstallAddon() builtin. It asks "Install this add-on?" and then lists
    what else will be installed; this function answers both, once each, the way a person would (Yes, then OK), and logs every step.
    `sleep(seconds)` returns True when the app is ending (Monitor.waitForAbort)."""
    sleep = sleep or (lambda seconds: time.sleep(seconds) or False)
    has = lambda id: xbmc.getCondVisibility('System.HasAddon(%s)' % id)
    try:
        if not has(REPO):
            log('install: no %s bundled; nothing to ask Kodi for' % REPO)
            return False
        if all(has(id) for id in INSTALLED):
            return True
        for attempt in range(1, tries + 1):
            answered = {'yes': 0, 'ok': 0}
            xbmc.executebuiltin('InstallAddon(%s)' % INSTALLED[0], False)
            log('install: attempt %d asked Kodi for %s' % (attempt, INSTALLED[0]))
            waited = 0.0
            busy_seen, quiet, yes_at = False, 0, None
            while waited < wait_seconds:
                if sleep(1.0):
                    return False
                waited += 1.0
                if all(has(id) for id in INSTALLED):
                    log('install: The Loop installed from %s (attempt %d, %d s; answered Yes %d, OK %d)' % (REPO, attempt, waited, answered['yes'], answered['ok']))
                    return True
                if answered['yes'] < 3 and xbmc.getCondVisibility('Window.IsActive(yesnodialog)'):
                    xbmc.executebuiltin('SendClick(11)')   # Yes
                    answered['yes'] += 1
                    yes_at = yes_at if yes_at is not None else waited
                elif answered['ok'] < 3 and xbmc.getCondVisibility('Window.IsActive(selectdialog)'):
                    xbmc.executebuiltin('SendClick(5)')    # OK on "The following additional add-ons will be installed"
                    answered['ok'] += 1
                # Kodi shows its progress card while it downloads; when the card has gone and the add-on is still not there the attempt has ended (owner log 14f930eb: a
                # dependency download timed out and Kodi gave up after 61 s, but this loop waited the whole 75 s before asking again).
                if any(xbmc.getCondVisibility('Window.IsActive(%s)' % w) for w in BUSY_CARDS):
                    busy_seen, quiet = True, 0
                elif busy_seen and answered['yes']:
                    quiet += 1
                    if quiet >= QUIET_AFTER:
                        log('install: attempt %d ended without the add-on after %d s (answered Yes %d, OK %d)' % (attempt, waited, answered['yes'], answered['ok']))
                        break
                elif not busy_seen and yes_at is not None and waited - yes_at >= NO_CARD_AFTER:
                    log('install: attempt %d showed no progress card %d s after Yes (answered Yes %d, OK %d); asking again' % (attempt, waited - yes_at, answered['yes'], answered['ok']))
                    break
            if waited >= wait_seconds:
                log('install: attempt %d did not finish in %d s (answered Yes %d, OK %d)' % (attempt, wait_seconds, answered['yes'], answered['ok']))
            xbmc.executebuiltin('UpdateAddonRepos')   # the repositories may not have been read yet
            if sleep(between):
                return False
        return False
    except Exception as exc:
        log('install: skipped (%s)' % type(exc).__name__)
        return False


class Guard:
    """A marker file around each add-on's walk. If the app ends during a walk the marker stays; the next walk finds it, never walks that add-on
    again for this build and says so, so a crash cannot repeat on every start."""

    def __init__(self, path, build=''):
        self.path, self.build = path, build
        self.state = {}
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            if data.get('build') == build:
                self.state = {k: v for k, v in (data.get('plugins') or {}).items() if v in ('running', 'crashed')}
        except (OSError, ValueError, AttributeError):
            pass
        for plugin, status in list(self.state.items()):
            if status == 'running':
                self.state[plugin] = 'crashed'
        self._save()

    def skip(self, plugin):
        return self.state.get(plugin) == 'crashed'

    def begin(self, plugin):
        self.state[plugin] = 'running'
        self._save()

    def end(self, plugin):
        self.state.pop(plugin, None)
        self._save()

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump({'build': self.build, 'plugins': self.state}, f)
        except OSError:
            pass


def build_id(here=os.path.dirname(os.path.abspath(__file__))):
    """The installed build's commit (bootstrap/build.json), or '' when unknown."""
    try:
        return str(json.load(open(os.path.join(here, '..', '..', 'build.json'), encoding='utf-8')).get('commit') or '')
    except (OSError, ValueError, AttributeError):
        return ''


def log_lines(result):
    """The first LOG_LINES lines of the tree for kodi.log, one folder or item per line."""
    lines = []
    for plugin, data in result['plugins'].items():
        if data.get('error'):
            lines.append('%s: %s' % (plugin, data['error']))
        for n in data['nodes']:
            lines.append('%s %s%s | %s | %s%s%s' % (plugin.split('.')[-1], '  ' * n['depth'], 'folder' if n['folder'] else 'item', n['label'], n['path'],
                                                  ' | %d items' % n['items'] if n['folder'] else '', ' | ' + n['error'] if n['error'] else ''))
    return lines[:LOG_LINES]


ASK = 'KodiIOS.SportsDiscover'   # Home window property: the Sports page sets it; the service runs the walk
RETRY = 10 * 60   # an earlier discovery that listed no add-on at all (they were not installed yet) is tried again after this


def due(path, now, exists=os.path.exists, mtime=os.path.getmtime, wait=EVERY):
    """True when no discovery has been written in the last `wait` seconds."""
    try:
        return not exists(path) or now - mtime(path) >= wait
    except OSError:
        return True


def wait_for(path, read=None, build=''):
    """EVERY when the last discovery listed at least one add-on, else RETRY: build 544's first run found the add-ons missing (build 538
    had saved an empty answer) and so skipped the walk for twelve hours, which hid the Loop add-ons that had since been installed."""
    try:
        if read:
            data = read(path)
        else:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
        if build and data.get('build') != build:
            return 0   # a different build than the one that made the answer: look again once (the add-ons or the walk may have changed)
        return EVERY if any(d.get('nodes') for d in (data.get('plugins') or {}).values()) else RETRY
    except (OSError, ValueError, AttributeError):
        return RETRY


def discover_once(xbmc, xbmcvfs, log, now=time.time):
    """Run a discovery unless one ran lately; write the tree and log it. Blocks for up to about 75 seconds: call it on its own thread."""
    if not WALK:
        return None
    folder = xbmcvfs.translatePath(FOLDER)
    path = os.path.join(folder, OUT)
    if not due(path, now(), wait=wait_for(path, build=build_id())):
        return None
    def each(plugin, part):   # logged as each add-on finishes: a log exported early still has the first ones
        for line in log_lines(part):
            log('discovery: ' + line)
    log('discovery: started')
    ensure_installed(xbmc, log)
    guard = Guard(os.path.join(folder, GUARD), build_id())
    result = discover(kodi_rpc(xbmc), now=now, progress=each, build=build_id(), note=lambda line: log('discovery: ' + line), guard=guard)
    os.makedirs(folder, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    log('discovery: written to %s (%d add-ons listed)' % (OUT, sum(1 for d in result['plugins'].values() if d['nodes'])))
    return result


class LoopProvider:
    """The Loop as a provider. There is no adapter yet, so every call says "no source" and, once per process, starts the discovery."""

    def __init__(self, starter=None):
        self.started = False
        self.starter = starter or self._start

    def _start(self):
        """Ask the service to run the discovery. Owner log 70f32729: it used to run on a thread of the page's own script, which Kodi ends
        when the page closes, so a walk that takes a minute or more never finished (nothing was logged). The service lives as long as the app."""
        try:
            import xbmcgui
        except ImportError:   # not inside Kodi (tests, tools): nothing to list
            return
        try:
            xbmcgui.Window(10000).setProperty(ASK, '1')
        except Exception:
            pass

    def _none(self):
        if not self.started:
            self.started = True
            self.starter()
        raise sports_model.SportsUnavailable('no adapter for The Loop yet')

    def refresh(self):
        self._none()

    def overview(self):
        self._none()

    def live_games(self, league=None):
        self._none()

    def upcoming_games(self, league=None):
        self._none()

    def leagues(self):
        self._none()

    def game(self, gid):
        self._none()


def serve(xbmc, xbmcvfs, xbmcgui, wait, log, first_delay=45, every=5):
    """The service's loop: a walk first_delay seconds after startup (the Loop add-ons need the app up), then whenever the Sports page asks. discover_once itself
    skips a walk that is not due (twelve hours after a good one, ten minutes after an empty one, and again for each new build)."""
    if not WALK:
        return
    window = xbmcgui.Window(10000)
    if wait(first_delay):
        return
    asked = window.getProperty(ASK) == '1'   # only when the Sports page asked (a walk at every start ended the app in build 548)
    while True:
        if asked:
            window.clearProperty(ASK)
            try:
                discover_once(xbmc, xbmcvfs, log)
            except Exception as exc:   # a walk must never stop the service
                log('discovery: skipped (%s)' % type(exc).__name__)
        if wait(every):
            return
        asked = window.getProperty(ASK) == '1'
