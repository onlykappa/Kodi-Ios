"""Sports: The Loop's provider, step 1 (DEC-057): discovery of its menu tree, bounded and read-only; no adapter yet, so no source."""
import json
import os
import sys
import tempfile
import types
from unittest.mock import patch
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_loop as sl  # noqa: E402
import sports_model as sm  # noqa: E402
import sports_provider as sp  # noqa: E402


def folder(label, path):
    return {'label': label, 'file': path, 'filetype': 'directory'}


def item(label, path, plot=''):
    return {'label': label, 'file': path, 'filetype': 'file', 'plot': plot}


TREE = {
    'plugin://a/': [folder('Live', 'plugin://a/live'), folder('Leagues', 'plugin://a/leagues'), item('Settings', 'plugin://a/settings')],
    'plugin://a/live': [item('NFL | PIT vs CLE', 'plugin://a/play?id=1', 'Steelers at Browns'), folder('Today', 'plugin://a/today')],
    'plugin://a/leagues': [folder('NFL', 'plugin://a/nfl'), folder('NBA', 'plugin://a/nba')],
    'plugin://a/today': [folder('Deep', 'plugin://a/deep')],
    'plugin://a/nfl': [item('Game', 'plugin://a/play?id=2')],
    'plugin://a/nba': [],
    'plugin://a/deep': [item('Too deep', 'plugin://a/play?id=3')],
}


class Rpc:
    def __init__(self, tree=None, fail=()):
        self.tree, self.fail, self.calls = TREE if tree is None else tree, set(fail), []

    def __call__(self, method, params=None):
        self.calls.append((method, (params or {}).get('directory')))
        path = params['directory']
        if path in self.fail or path not in self.tree:
            raise ValueError('Failed to get directory')
        return {'files': self.tree[path]}


class Walk(unittest.TestCase):
    def test_folders_are_listed_and_items_are_only_recorded(self):
        rpc = Rpc()
        nodes = sl.walk(rpc, 'plugin://a/')
        self.assertEqual({m for m, _ in rpc.calls}, {'Files.GetDirectory'})   # read-only: nothing is played or resolved
        listed = [p for _, p in rpc.calls]
        self.assertNotIn('plugin://a/play?id=1', listed)
        self.assertNotIn('plugin://a/settings', listed)
        labels = [(n['depth'], n['label'], n['folder']) for n in nodes]
        self.assertIn((2, 'NFL | PIT vs CLE', False), labels)   # an item sits one level below the folder that lists it
        self.assertIn((0, '', True), labels)
        self.assertIn((1, 'Live', True), labels)

    def test_depth_is_bounded(self):
        nodes = sl.walk(Rpc(), 'plugin://a/', depth=3)
        self.assertNotIn('Too deep', [n['label'] for n in nodes])   # three levels: the folder 'Deep' is seen, its contents are not listed
        self.assertIn('Deep', [n['label'] for n in nodes])
        self.assertLessEqual(max(n['depth'] for n in nodes), 3)
        shallow = sl.walk(Rpc(), 'plugin://a/', depth=1)
        self.assertEqual([n['depth'] for n in shallow], [0, 1, 1, 1])

    def test_a_flood_of_items_does_not_starve_the_folders(self):
        tree = {'plugin://f/': [item('E%d' % i, 'plugin://f/e%d' % i) for i in range(300)] + [folder('Leagues', 'plugin://f/leagues')],
                'plugin://f/leagues': [item('NFL', 'plugin://f/nfl')]}
        nodes = sl.walk(Rpc(tree), 'plugin://f/')
        self.assertEqual(sum(1 for n in nodes if n['depth'] == 1 and not n['folder']), sl.SAMPLES)
        self.assertEqual(next(n for n in nodes if n['depth'] == 0)['items'], 301)   # the count is kept
        self.assertIn('NFL', [n['label'] for n in nodes])

    def test_the_number_of_nodes_is_bounded(self):
        big = {'plugin://b/': [folder('F%d' % i, 'plugin://b/%d' % i) for i in range(50)]}
        big.update({'plugin://b/%d' % i: [item('I%d' % j, 'plugin://b/p%d%d' % (i, j)) for j in range(50)] for i in range(50)})
        self.assertLessEqual(len(sl.walk(Rpc(big), 'plugin://b/', nodes=60)), 60)

    def test_the_time_is_bounded(self):
        ticks = iter(range(0, 1000, 10))
        nodes = sl.walk(Rpc(), 'plugin://a/', clock=lambda: next(ticks), seconds=25)
        self.assertLessEqual(len(nodes), 4)   # the clock moves 10 s a look: it stops after about three folders

    def test_a_failing_folder_is_recorded_and_the_rest_goes_on(self):
        nodes = sl.walk(Rpc(fail=['plugin://a/live']), 'plugin://a/')
        live = next(n for n in nodes if n['label'] == 'Live')
        self.assertTrue(live['folder'])
        broken = next(n for n in nodes if n['path'] == 'plugin://a/live' and n['depth'] == 1 and n['error'])
        self.assertIn('ValueError', broken['error'])
        self.assertIn('NFL', [n['label'] for n in nodes])

    def test_long_text_is_cut_and_marked(self):
        nodes = sl.walk(Rpc({'plugin://c/': [item('x' * 300, 'plugin://c/' + 'y' * 400, 'z' * 300)]}), 'plugin://c/')
        n = nodes[1]
        self.assertTrue(n['label'].endswith('[cut]') and len(n['label']) < 100)
        self.assertTrue(n['path'].endswith('[cut]') and n['plot'].endswith('[cut]'))


class Discover(unittest.TestCase):
    def test_every_loop_add_on_is_tried_and_a_missing_one_says_so(self):
        tree = {'plugin://%s/' % sl.PLUGINS[0]: [item('Hello', 'plugin://x/1')]}
        result = sl.discover(Rpc(tree), now=lambda: 123)
        self.assertEqual((result['time'], sorted(result['plugins'])), (123, sorted(sl.PLUGINS)))
        self.assertEqual(result['plugins'][sl.PLUGINS[0]]['nodes'][1]['label'], 'Hello')
        self.assertIn('ValueError', result['plugins'][sl.PLUGINS[1]]['nodes'][0]['error'])

    def test_an_empty_earlier_discovery_is_retried_soon_but_a_good_one_keeps_for_twelve_hours(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'd.json')
            self.assertEqual(sl.wait_for(path), sl.RETRY)   # none yet
            json.dump({'plugins': {'a': {'nodes': []}, 'b': {'nodes': [], 'error': 'ValueError'}}}, open(path, 'w'))
            self.assertEqual(sl.wait_for(path), sl.RETRY)   # every add-on was missing (build 538)
            json.dump({'plugins': {'a': {'nodes': []}, 'b': {'nodes': [{'label': 'Live'}]}}}, open(path, 'w'))
            self.assertEqual(sl.wait_for(path), sl.EVERY)
            self.assertFalse(sl.due(path, os.path.getmtime(path) + 60, wait=sl.RETRY))
            self.assertTrue(sl.due(path, os.path.getmtime(path) + sl.RETRY + 1, wait=sl.RETRY))

    def test_a_new_build_looks_again_and_each_add_on_is_logged_as_it_finishes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'd.json')
            json.dump({'build': 'aaa', 'plugins': {'b': {'nodes': [{'label': 'Live'}]}}}, open(path, 'w'))
            self.assertEqual(sl.wait_for(path, build='aaa'), sl.EVERY)
            self.assertEqual(sl.wait_for(path, build='bbb'), 0)
            self.assertTrue(sl.due(path, os.path.getmtime(path) + 1, wait=0))
        seen = []
        tree = {'plugin://%s/' % sl.PLUGINS[0]: [item('Hello', 'plugin://x/1')]}
        result = sl.discover(Rpc(tree), progress=lambda plugin, part: seen.append((plugin, sorted(part['plugins']))), build='abc')
        self.assertEqual([p for p, _ in seen], list(sl.PLUGINS))
        self.assertEqual(result['build'], 'abc')

    def test_each_folder_is_logged_as_it_answers_with_its_time(self):
        lines = []
        tree = {'plugin://x/': [folder('Live', 'plugin://x/live'), item('Hello', 'plugin://x/1')], 'plugin://x/live': [item('G1', 'plugin://x/2')]}
        sl.walk(Rpc(tree), 'plugin://x/', note=lines.append)
        self.assertEqual(len(lines), 2)
        self.assertIn('2 items in', lines[0])
        self.assertTrue(lines[1].startswith('  Live 1 items in'))

    @patch.object(sl, 'WALK', True)
    def test_the_explicit_legacy_diagnostic_only_runs_when_asked(self):
        props = {}
        window = types.SimpleNamespace(setProperty=lambda k, v: props.__setitem__(k, v), getProperty=lambda k: props.get(k, ''),
                                       clearProperty=lambda k: props.pop(k, None))
        gui = types.SimpleNamespace(Window=lambda ident: window)
        with patch.dict(sys.modules, xbmcgui=gui):
            sl.LoopProvider()._start()
        self.assertEqual(props, {sl.ASK: '1'})
        # the service: nothing at startup; a walk only when the page has asked
        walks, waits = [], iter([False, False, False, True])
        with patch.object(sl, 'discover_once', lambda *a: walks.append(1)):
            sl.serve(None, None, gui, lambda seconds: next(waits), lambda text: None, first_delay=1, every=1)
        self.assertEqual(walks, [1])            # the property was set above by the page
        props.clear()
        walks.clear()
        waits = iter([False, False, False, True])
        with patch.object(sl, 'discover_once', lambda *a: walks.append(1)):
            sl.serve(None, None, gui, lambda seconds: next(waits), lambda text: None, first_delay=1, every=1)
        self.assertEqual(walks, [])             # not asked: no walk
        self.assertIn('ASK', dir(sl))

    def test_legacy_walk_is_replaced_by_the_on_demand_catalog(self):
        self.assertFalse(sl.WALK)
        sl.serve(None,None,None,lambda seconds: self.fail('disabled walker waited'),lambda message:None)

    def test_ensure_installed_uses_the_builtin_and_answers_its_two_dialogs(self):
        # Owner logs a29d000e/983388ce: Kodi 21.3 has no Addons.InstallAddon ("Method not found."), so nothing was ever installed (ISSUE-595).
        has = {sl.REPO: True, 'plugin.video.the-loop': False}
        dialogs = ['yesnodialog', 'selectdialog']
        sent = []

        def builtin(command, wait=True):
            sent.append(command)
            if command == 'SendClick(5)':
                has['plugin.video.the-loop'] = True   # Kodi's installer also pulls in LoopTV, Loop Guide, JetExtractors

        def visible(cond):
            if cond.startswith('System.HasAddon'):
                return has[cond.split('(')[1][:-1]]
            return bool(dialogs) and cond == 'Window.IsActive(%s)' % dialogs[0]

        def sleep(seconds):
            if dialogs and sent and sent[-1] in ('SendClick(11)',):
                dialogs.pop(0)
            elif dialogs and len(sent) >= 1 and sent[-1] == 'InstallAddon(plugin.video.the-loop)':
                pass
            return False
        xbmc = types.SimpleNamespace(getCondVisibility=visible, executeBuiltin=builtin, executebuiltin=builtin)
        lines = []
        self.assertTrue(sl.ensure_installed(xbmc, lines.append, sleep, wait_seconds=10, between=1))
        self.assertEqual(sent[0], 'InstallAddon(plugin.video.the-loop)')
        self.assertIn('SendClick(11)', sent)
        self.assertEqual(sent[-1], 'SendClick(5)')
        self.assertTrue(any('installed from' in line for line in lines))
        sent.clear()   # already installed: asks nothing again
        self.assertTrue(sl.ensure_installed(xbmc, lambda text: None, sleep))
        self.assertEqual(sent, [])

    def test_an_attempt_whose_progress_card_closed_without_the_add_on_is_retried_at_once(self):
        # Owner log 14f930eb (iPhone 7): a dependency download timed out, Kodi gave up after 61 s; the 75 s wait then ran on for 54 s more.
        has = {sl.REPO: True, 'plugin.video.the-loop': False}
        clock = {'t': 0}
        sent = []

        def builtin(command, wait=True):
            sent.append(command)

        def visible(cond):
            if cond.startswith('System.HasAddon'):
                return has[cond.split('(')[1][:-1]]
            if cond == 'Window.IsActive(yesnodialog)':
                return clock['t'] == 1
            if cond == 'Window.IsActive(progressdialog)':
                return 2 <= clock['t'] <= 6
            return False

        def sleep(seconds):
            clock['t'] += 1
            if len(sent) and sent.count('InstallAddon(plugin.video.the-loop)') >= 2 and clock['t'] > 20:
                has['plugin.video.the-loop'] = True
            return False
        xbmc = types.SimpleNamespace(getCondVisibility=visible, executeBuiltin=builtin, executebuiltin=builtin)
        lines = []
        sl.ensure_installed(xbmc, lines.append, sleep, wait_seconds=75, between=1, tries=2)
        self.assertTrue(any('ended without the add-on' in line for line in lines))
        self.assertFalse(any('did not finish in 75 s' in line for line in lines[:1]))
        self.assertLess(clock['t'], 60)

    def test_an_attempt_with_no_card_at_all_is_asked_again_after_a_while(self):
        # Rig, 2026-12-04: Kodi answered Yes and then did nothing for the whole 75 s while it read the repositories; no progress card ever showed.
        has = {sl.REPO: True, 'plugin.video.the-loop': False}
        clock = {'t': 0}
        sent = []

        def builtin(command, wait=True):
            sent.append(command)

        def visible(cond):
            if cond.startswith('System.HasAddon'):
                return has[cond.split('(')[1][:-1]]
            return cond == 'Window.IsActive(yesnodialog)' and clock['t'] == 1

        def sleep(seconds):
            clock['t'] += 1
            if sent.count('InstallAddon(plugin.video.the-loop)') >= 2 and clock['t'] > 40:
                has['plugin.video.the-loop'] = True
            return False
        xbmc = types.SimpleNamespace(getCondVisibility=visible, executebuiltin=builtin)
        lines = []
        self.assertTrue(sl.ensure_installed(xbmc, lines.append, sleep, wait_seconds=75, between=1, tries=2))
        self.assertTrue(any('showed no progress card' in line for line in lines))
        self.assertLess(clock['t'], 60)

    def test_ensure_installed_does_nothing_without_the_repository_bundled(self):
        xbmc = types.SimpleNamespace(getCondVisibility=lambda cond: False, executebuiltin=lambda *a: (_ for _ in ()).throw(AssertionError('should not ask')))
        self.assertFalse(sl.ensure_installed(xbmc, lambda text: None))

    def test_a_failed_install_is_tried_a_bounded_number_of_times_and_never_raises(self):
        has = {sl.REPO: True, 'plugin.video.the-loop': False}
        sent = []
        xbmc = types.SimpleNamespace(getCondVisibility=lambda cond: has.get(cond.split('(')[1][:-1], False) if cond.startswith('System.HasAddon') else False,
                                     executebuiltin=lambda command, wait=True: sent.append(command))
        lines = []
        self.assertFalse(sl.ensure_installed(xbmc, lines.append, lambda seconds: False, wait_seconds=3, between=1))
        self.assertEqual(sent.count('InstallAddon(plugin.video.the-loop)'), sl.INSTALL_TRIES)
        self.assertEqual(sent.count('UpdateAddonRepos'), sl.INSTALL_TRIES)   # the repositories are read again between attempts
        self.assertEqual(sum('did not finish' in line for line in lines), sl.INSTALL_TRIES)

    def test_an_ending_app_stops_the_install_at_once(self):
        has = {sl.REPO: True, 'plugin.video.the-loop': False}
        xbmc = types.SimpleNamespace(getCondVisibility=lambda cond: has.get(cond.split('(')[1][:-1], False) if cond.startswith('System.HasAddon') else False,
                                     executebuiltin=lambda *a: None)
        self.assertFalse(sl.ensure_installed(xbmc, lambda text: None, lambda seconds: True))

    def test_the_crew_is_held_back_until_its_crash_is_understood(self):
        asked = []

        class Spy(Rpc):
            def __call__(self, method, params=None):
                asked.append((params or {}).get('directory'))
                return super().__call__(method, params)
        sl.discover(Spy({}), now=lambda: 1)
        self.assertNotIn('plugin.video.thecrew', ' '.join(a or '' for a in asked))
        self.assertIn('plugin.video.thecrew', sl.HELD_BACK)
        self.assertEqual(sl.START['plugin.video.thecrew'], 'plugin://plugin.video.thecrew/?action=bluehat')   # kept for when it is added back

    def test_an_add_on_that_ended_the_app_is_not_walked_again(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'g.json')
            first = sl.Guard(path, 'b1')
            first.begin('plugin.video.looptv')            # the app ends here: no end()
            second = sl.Guard(path, 'b1')                  # the next start
            self.assertTrue(second.skip('plugin.video.looptv'))
            self.assertFalse(second.skip('plugin.video.the-loop'))
            walked = []
            tree = {'plugin://%s/' % sl.PLUGINS[0]: [item('Hello', 'plugin://x/1')]}
            result = sl.discover(Rpc(tree), guard=second, note=walked.append)
            self.assertIn('skipped', result['plugins']['plugin.video.looptv']['error'])
            self.assertTrue(any('skipping plugin.video.looptv' in w for w in walked))
            self.assertFalse(sl.Guard(path, 'b1').skip('plugin.video.the-loop'))   # finished walks leave no marker
            self.assertTrue(sl.Guard(path, 'b1').skip('plugin.video.looptv'))     # the crashed one stays skipped
            self.assertFalse(sl.Guard(path, 'b2').skip('plugin.video.looptv'))    # a new build tries again

    def test_the_log_is_short_and_says_what_is_there(self):
        tree = {'plugin://%s/' % sl.PLUGINS[0]: [folder('Live', 'plugin://x/live')] + [item('G%d' % i, 'plugin://x/%d' % i) for i in range(300)],
                'plugin://x/live': [item('One', 'plugin://x/1')]}   # (the folder is listed; its entry says "Live")
        lines = sl.log_lines(sl.discover(Rpc(tree)))
        self.assertLessEqual(len(lines), sl.LOG_LINES)
        self.assertTrue(lines[0].startswith('the-loop folder |'))
        self.assertTrue(any('folder | Live |' in line for line in lines))

    def test_kodis_rpc_answers_and_errors(self):
        xbmc = types.SimpleNamespace(executeJSONRPC=lambda body: json.dumps({'result': {'files': [1]}}))
        self.assertEqual(sl.kodi_rpc(xbmc)('Files.GetDirectory', {}), {'files': [1]})
        bad = types.SimpleNamespace(executeJSONRPC=lambda body: json.dumps({'error': {'message': 'nope'}}))
        with self.assertRaises(ValueError):
            sl.kodi_rpc(bad)('Files.GetDirectory', {})


class Once(unittest.TestCase):
    @patch.object(sl, 'WALK', True)
    def test_it_runs_once_a_day_and_writes_the_tree_and_the_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            xbmc = types.SimpleNamespace(executeJSONRPC=lambda body: json.dumps({'result': {'files': [item('Hi', 'plugin://x/1')]}}))
            xbmcvfs = types.SimpleNamespace(translatePath=lambda p: tmp + '/')
            lines = []
            first = sl.discover_once(xbmc, xbmcvfs, lines.append, now=lambda: 5000)
            self.assertIsNotNone(first)
            with open(os.path.join(tmp, sl.OUT), encoding='utf-8') as fh:
                saved = json.load(fh)
            self.assertEqual(sorted(saved['plugins']), sorted(sl.PLUGINS))
            self.assertTrue(any('discovery:' in l and 'Hi' in l for l in lines))
            self.assertIn('written to', lines[-1])
            before = len(lines)
            self.assertIsNone(sl.discover_once(xbmc, xbmcvfs, lines.append, now=lambda: os.path.getmtime(os.path.join(tmp, sl.OUT)) + 60))
            self.assertEqual(len(lines), before)   # lately done: nothing again
            self.assertIsNotNone(sl.discover_once(xbmc, xbmcvfs, lines.append, now=lambda: os.path.getmtime(os.path.join(tmp, sl.OUT)) + sl.EVERY + 1))

    def test_due(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'x')
            self.assertTrue(sl.due(path, 100))
            open(path, 'w').close()
            m = os.path.getmtime(path)
            self.assertFalse(sl.due(path, m + 10))
            self.assertTrue(sl.due(path, m + sl.EVERY))


class Provider(unittest.TestCase):
    def test_no_adapter_yet_so_no_source_and_the_discovery_starts_once(self):
        started = []
        p = sl.LoopProvider(starter=lambda: started.append(1))
        for call in (p.overview, p.live_games, p.upcoming_games, p.leagues, p.refresh, lambda: p.game('x')):
            with self.assertRaises(sm.SportsUnavailable):
                call()
        self.assertEqual(started, [1])

    def test_pages_get_it_when_nothing_is_forced(self):
        # Owner, 2026-11-20: ESPN supplies every list, time, score and league; Crew is asked only for one game's sources (sports_hybrid.py).
        import sports_espn
        import sports_hybrid
        os.environ.pop('KODI_IOS_SPORTS', None)
        sp.reset()
        try:
            provider = __import__('sports_filter').unwrap(sp.get())
            self.assertIsInstance(provider, sports_hybrid.HybridProvider)
            self.assertIsInstance(provider.espn, sports_espn.EspnProvider)
            self.assertEqual(provider.espn.ttl, sports_hybrid.TTL)
            with patch.object(sports_espn, 'fetch_json', side_effect=OSError('offline')):   # no network in the tests
                with self.assertRaises(sm.SportsUnavailable):
                    sp.get().overview()
        finally:
            sp.reset()



class LoopListings(unittest.TestCase):
    def test_a_path_read_lately_is_answered_from_memory_and_a_failure_is_not_kept(self):
        import sports_provider
        calls, now = [], [0.0]
        def read(path):
            calls.append(path)
            if path == 'bad':
                raise RuntimeError('no')
            return [path]
        get = sports_provider.cached_listing(read, clock=lambda: now[0], ttl=120, store={})
        self.assertEqual(get('a'), ['a'])
        self.assertEqual(get('a'), ['a'])
        self.assertEqual(calls, ['a'])
        now[0] = 121
        get('a')
        self.assertEqual(calls, ['a', 'a'])
        for _ in range(2):
            with self.assertRaises(RuntimeError):
                get('bad')
        self.assertEqual(calls.count('bad'), 2)

    def test_finding_the_providers_counts_against_the_budget(self):
        import sports_provider
        import threading
        gate = threading.Event()
        def slow(**kw):
            gate.wait(3)
            return []
        began = time.monotonic()
        self.assertEqual(sports_provider.loop_sources({'id': 'g'}, discover=slow, budget=0.4), [])
        self.assertLess(time.monotonic() - began, 2)
        gate.set()


class Bundled(unittest.TestCase):
    """The Loop family ships in the app: set-up enables it and writes the origin Kodi's installer would have given it (no download)."""

    def database(self, rows):
        import sqlite3
        path = os.path.join(tempfile.mkdtemp(), 'Addons33.db')
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE installed (id INTEGER PRIMARY KEY, addonID TEXT UNIQUE, enabled BOOLEAN, installDate TEXT, lastUpdated TEXT, lastUsed TEXT, origin TEXT NOT NULL DEFAULT \'\', disabledReason INTEGER NOT NULL DEFAULT 0)')
            db.executemany('INSERT INTO installed (addonID, enabled, origin) VALUES (?,1,?)', rows)
        return path

    def origins(self, path):
        import sqlite3
        with sqlite3.connect(path) as db:
            return dict(db.execute('SELECT addonID, origin FROM installed'))

    def test_origin_is_written_for_the_loop_family_only(self):
        path = self.database([('plugin.video.the-loop', ''), ('script.module.jetextractors', ''), ('plugin.video.thecrew', ''),
                              ('plugin.video.looptv', sl.REPO)])
        self.assertEqual(sl.stamp_origin(path), 4)   # two corrected, loopguide and jetproxy had no row yet and get one (off) so the origin is there before they are switched on
        got = self.origins(path)
        self.assertEqual((got['plugin.video.loopguide'], got['plugin.video.jetproxy']), (sl.REPO, sl.REPO))
        self.assertEqual(got['plugin.video.the-loop'], sl.REPO)
        self.assertEqual(got['script.module.jetextractors'], sl.REPO)
        self.assertEqual(got['plugin.video.thecrew'], '')   # nobody else's row is touched
        self.assertEqual(sl.stamp_origin(path), 0)   # already right: nothing written again

    def test_missing_database_is_not_an_error(self):
        self.assertEqual(sl.stamp_origin(os.path.join(tempfile.mkdtemp(), 'none', 'Addons33.db')), 0)

    def kodi(self, enabled, present=True):
        calls = []

        def rpc(text):
            request = json.loads(text)
            id = request['params']['addonid']
            if request['method'] == 'Addons.GetAddonDetails':
                if not present:
                    return json.dumps({'error': {'code': -32602}})
                return json.dumps({'result': {'addon': {'enabled': enabled.get(id, True)}}})
            calls.append(id)
            enabled[id] = True
            return json.dumps({'result': 'OK'})
        return types.SimpleNamespace(executeJSONRPC=rpc), calls

    def test_off_add_ons_are_switched_on_and_origin_written(self):
        path = self.database([('plugin.video.the-loop', '')])
        enabled = {'plugin.video.the-loop': False, 'script.module.pytz': False}
        xbmc, calls = self.kodi(enabled)
        xbmcvfs = types.SimpleNamespace(translatePath=lambda p: path)
        lines = []
        self.assertTrue(sl.ensure_bundled(xbmc, xbmcvfs, lines.append))
        self.assertEqual(sorted(calls), ['plugin.video.the-loop', 'script.module.pytz'])
        self.assertLess(calls.index('script.module.pytz'), calls.index('plugin.video.the-loop'))   # modules before the plugin
        self.assertEqual(self.origins(path)['plugin.video.the-loop'], sl.REPO)

    def test_not_in_this_app_falls_back_to_the_repository_route(self):
        xbmc, calls = self.kodi({}, present=False)
        self.assertFalse(sl.ensure_bundled(xbmc, types.SimpleNamespace(translatePath=lambda p: p), lambda text: None))
        self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main()
