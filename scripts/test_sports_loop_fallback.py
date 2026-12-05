"""The Loop's sources (owner, 2026-11-29: "we need the loop in case the crew doesn't work", then "more sources the better"): asked for with Crew's, merged, never in the way of Crew's."""
import os
import sys
import time
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import sports_independent
import sports_provider as sp

GAME = {'id': 'espn:NBA:1', 'league': 'NBA', 'league_name': 'NBA', 'sport': 'basketball', 'state': 'live', 'start': int(time.time()) - 600,
        'away': {'code': 'BKN', 'name': 'Brooklyn Nets', 'score': 50}, 'home': {'code': 'CHA', 'name': 'Charlotte Hornets', 'score': 40}, 'joiner': 'at', 'clock': '', 'left': None}
ROUTE = 'plugin://plugin.video.the-loop/?mode=play&id=1'


class Worker:
    def __init__(self, name, items=None, fail=False, delay=0):
        self.name, self.items, self.fail, self.delay = name, items or [], fail, delay
    def get_items(self):
        if self.delay:
            time.sleep(self.delay)
        if self.fail:
            raise RuntimeError('x')
        return self.items


def item(title='Brooklyn Nets vs Charlotte Hornets', route=ROUTE):
    return SimpleNamespace(title=title, league='NBA', status='LIVE', starttime=datetime.fromtimestamp(GAME['start']), links=[sports_independent.Link(route)])


class LoopSources(unittest.TestCase):
    def test_a_provider_that_has_the_game_gives_a_source(self):
        got = sp.loop_sources(GAME, discover=lambda **kw: [Worker('Loop FawaNews', [item()])], budget=5)
        self.assertEqual(len(got), 1); self.assertEqual(got[0]['addon'], 'Loop FawaNews')

    def test_a_failing_or_empty_provider_is_skipped_and_the_rest_still_answer(self):
        workers = [Worker('Loop A', fail=True), Worker('Loop B'), Worker('Loop C', [item()])]
        self.assertEqual([s['addon'] for s in sp.loop_sources(GAME, discover=lambda **kw: workers, budget=5)], ['Loop C'])

    def test_another_game_matches_nothing(self):
        self.assertEqual(sp.loop_sources(GAME, discover=lambda **kw: [Worker('Loop A', [item('Lakers vs Celtics')])], budget=5), [])

    def test_a_slow_provider_is_left_behind_after_the_budget(self):
        began = time.monotonic()
        got = sp.loop_sources(GAME, discover=lambda **kw: [Worker('Loop Slow', [item()], delay=3)], budget=0.5)
        self.assertEqual(got, []); self.assertLess(time.monotonic() - began, 2.5)

    def test_only_the_first_providers_are_asked(self):
        asked = []
        class Counting(Worker):
            def get_items(self):
                asked.append(self.name); return []
        sp.loop_sources(GAME, discover=lambda **kw: [Counting('P%d' % n) for n in range(10)], budget=5, providers=3)
        self.assertEqual(sorted(asked), ['P0', 'P1', 'P2'])


class Alongside(unittest.TestCase):
    """The Loop's sources join Crew's for every game (owner, 2026-11-29: "more sources the better"): asked at the same time, added as each arrives."""
    def hybrid(self, crew, extra, found=None):
        import sports_hybrid
        class Espn:
            def game(self, gid):
                return dict(GAME)
            def refresh(self, block=False):
                pass
        h = sports_hybrid.HybridProvider(Espn(), crew, store=(lambda: '{}', lambda text: None), extra_sources=extra)
        if found:
            h.found[GAME['id']] = found
        return h

    def wait(self, h, token):
        end = time.monotonic() + 5
        while h.searching_game(GAME['id'], token) and time.monotonic() < end:
            time.sleep(0.02)

    def test_both_are_asked_and_their_sources_are_merged_crew_first(self):
        h = self.hybrid(lambda g, fresh=False: [{'id': 'c1'}, {'id': 'c2'}], lambda g: [{'id': 'l1'}, {'id': 'c1'}])
        token = h.request_game(GAME['id']); self.wait(h, token)
        self.assertEqual([x['id'] for x in h.found[GAME['id']]], ['c1', 'c2', 'l1'])   # Crew's first, then The Loop's, no duplicate
        self.assertFalse(h.game_search_failed(token))

    def test_the_search_ends_with_crews_and_the_loops_sources_join_later(self):
        gate = []
        def slow(g):
            time.sleep(0.4); gate.append(1); return [{'id': 'l1'}]
        h = self.hybrid(lambda g, fresh=False: [{'id': 'c1'}], slow)
        token = h.request_game(GAME['id'])
        time.sleep(0.15)
        self.assertFalse(h.searching_game(GAME['id'], token)); self.assertEqual([x['id'] for x in h.found[GAME['id']]], ['c1'])   # not held for the Loop's slow providers (owner, build 846: "stuck on Checking")
        deadline = time.time() + 3
        while gate != [1] and time.time() < deadline:
            time.sleep(0.02)
        time.sleep(0.1)
        self.assertEqual(sorted(x['id'] for x in h.found[GAME['id']]), ['c1', 'l1'])

    def test_a_failing_loop_never_hides_crew_and_a_failing_crew_never_hides_the_loop(self):
        def boom(*a, **k):
            raise OSError('x')
        h = self.hybrid(lambda g, fresh=False: [{'id': 'c1'}], boom); t = h.request_game(GAME['id']); self.wait(h, t)
        self.assertEqual([x['id'] for x in h.found[GAME['id']]], ['c1']); self.assertFalse(h.game_search_failed(t))
        h = self.hybrid(boom, lambda g: [{'id': 'l1'}]); t = h.request_game(GAME['id']); self.wait(h, t)
        deadline = time.time() + 3      # Crew fails at once and The Loop's sources join a moment later (a search must not stay "failed" once they have)
        while not h.found.get(GAME['id']) and time.time() < deadline:
            time.sleep(0.02)
        self.assertEqual([x['id'] for x in h.found[GAME['id']]], ['l1']); self.assertFalse(h.game_search_failed(t))

    def test_nothing_from_either_and_both_failing_is_an_error(self):
        def boom(*a, **k):
            raise OSError('x')
        h = self.hybrid(boom, boom); t = h.request_game(GAME['id']); self.wait(h, t)
        self.assertTrue(h.game_search_failed(t))

    def test_sources_found_earlier_get_the_loops_added_once(self):
        calls = []
        h = self.hybrid(lambda g, fresh=False: [], lambda g: calls.append(1) or [{'id': 'l1'}], found=[{'id': 'c1'}])
        h.request_game(GAME['id']); end = time.monotonic() + 3
        while len(h.found[GAME['id']]) < 2 and time.monotonic() < end:
            time.sleep(0.02)
        h.request_game(GAME['id']); time.sleep(0.1)
        self.assertEqual(sorted(x['id'] for x in h.found[GAME['id']]), ['c1', 'l1']); self.assertEqual(calls, [1])

    def test_the_real_provider_passes_the_loop_unless_switched_off(self):
        text = (ROOT / 'migration/bundled-bootstrap/resources/lib/sports_provider.py').read_text()
        self.assertIn("hybrid.extra_sources = lambda game: loop_sources(game", text); self.assertIn("KODI_IOS_SPORTS_LOOP", text)

    def test_without_the_loop_installed_nothing_is_asked(self):
        import sports_jet
        with patch.object(sports_jet, '_folder', return_value=None):
            self.assertEqual(sp.loop_sources(GAME), [])


if __name__ == '__main__':
    unittest.main()
