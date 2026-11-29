"""The Loop as a fallback source (owner, 2026-11-29: "we need the loop in case the crew doesn't work"): Crew first; The Loop's providers only when Crew has nothing."""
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


class Fallback(unittest.TestCase):
    def test_crew_first_the_loop_only_when_crew_has_nothing(self):
        with patch.object(sp, 'crew_sources', return_value=[{'id': 'c'}]), patch.object(sp, 'loop_sources', side_effect=AssertionError('asked')):
            self.assertEqual(sp.sources_for(GAME), [{'id': 'c'}])
        with patch.object(sp, 'crew_sources', return_value=[]), patch.object(sp, 'loop_sources', return_value=[{'id': 'l'}]):
            self.assertEqual(sp.sources_for(GAME), [{'id': 'l'}])

    def test_crew_failing_falls_back_and_a_loop_failure_is_an_empty_list(self):
        with patch.object(sp, 'crew_sources', side_effect=RuntimeError('crew')), patch.object(sp, 'loop_sources', return_value=[{'id': 'l'}]):
            self.assertEqual(sp.sources_for(GAME), [{'id': 'l'}])
        with patch.object(sp, 'crew_sources', return_value=[]), patch.object(sp, 'loop_sources', side_effect=OSError('loop')):
            self.assertEqual(sp.sources_for(GAME), [])

    def test_the_switch_keeps_crew_only(self):
        with patch.dict(os.environ, {'KODI_IOS_SPORTS_LOOP': 'off'}), patch.object(sp, 'crew_sources', return_value=[]), patch.object(sp, 'loop_sources', side_effect=AssertionError('asked')):
            self.assertEqual(sp.sources_for(GAME), [])

    def test_the_fresh_flag_reaches_crew_and_the_provider_uses_this_function(self):
        seen = []
        with patch.object(sp, 'crew_sources', side_effect=lambda g, fresh=False: seen.append(fresh) or [{'id': 'c'}]):
            sp.sources_for(GAME, fresh=True)
        self.assertEqual(seen, [True])
        self.assertIn('HybridProvider(espn, sources_for)', (ROOT / 'migration/bundled-bootstrap/resources/lib/sports_provider.py').read_text())

    def test_without_the_loop_installed_nothing_is_asked(self):
        import sports_jet
        with patch.object(sports_jet, '_folder', return_value=None):
            self.assertEqual(sp.loop_sources(GAME), [])


if __name__ == '__main__':
    unittest.main()
