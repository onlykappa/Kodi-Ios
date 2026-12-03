"""The background service must not wait for the first-run page before it starts its loops, and the skin lock must be set before anything can load Home.

iPhone 7 fresh install, build 925 (owner log, 2026-12-02): service.py showed the "Set up Kodi" page inside its own thread before starting the Sports loop, the Crew / DNS patch, the diagnostics
watcher and the set-up that gives TMDb Helper its source routes, so on a fresh install none of them ran (19 minutes, no start-up stage in the log): Sports found no sources, a searched show's
download opened only TMDb Helper. The same log showed 244 skin reloads: the patched Fuse Home schedules ReloadSkin() on every load while Home.FirstRun is unset unless KodiIOS.Activating is set,
and the lock was only set after the page. This test pins the order in the source."""
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SERVICE = (Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/service.py').read_text(encoding='utf-8')
RUN = SERVICE[SERVICE.index('def run():'):]


def at(text):
    found = RUN.find(text)
    if found < 0:
        raise AssertionError('not found in run(): %r' % text)
    return found


class Order(unittest.TestCase):
    def test_the_skin_lock_is_set_before_anything_starts_or_the_welcome_page_waits(self):
        lock = at("window.setProperty(LOCK,'true')")
        self.assertLess(lock, at('threading.Thread(target=sports_data_loop'))
        self.assertLess(lock, at('onboarding_state.pending'))

    def test_every_independent_loop_starts_before_the_welcome_page_can_block_set_up(self):
        wait = at('onboarding_state.pending')
        for loop in ('threading.Thread(target=sports_data_loop', 'threading.Thread(target=dns_override_loop', 'threading.Thread(target=continue_guard_loop',
                     'threading.Thread(target=diagnostics.watch', 'threading.Thread(target=vpn_look_loop', 'portrait_thread=threading.Thread(target=portrait.run_service'):
            self.assertLess(at(loop), wait, loop)

    def test_the_welcome_page_still_comes_before_the_mutable_skin_set_up(self):
        wait = at('onboarding_state.pending')
        self.assertLess(wait, at('def prepare_generated'))
        self.assertLess(wait, at('generate(skin,'))
        self.assertLess(wait, at('result=initialize('))

    def test_the_lock_is_cleared_in_the_finally_that_ends_set_up(self):
        self.assertRegex(RUN, r"finally:\s*\n\s*window\.clearProperty\(LOCK\)")

    def test_the_source_routes_are_written_before_the_welcome_page_can_block(self):
        early = at('early TMDb Helper player')
        self.assertLess(early, at('onboarding_state.pending('))
        self.assertLess(at('install_players(root'), at('onboarding_state.pending('))

    def test_an_interrupted_set_up_is_retried_once_without_a_dialog(self):
        self.assertLess(at("result=='IN PROGRESS'"), at("choice_sheet.choose({'heading':'Kodi iOS Reimagined'"))
        self.assertIn('retry_initialization(profile,api);continue', RUN)

    def test_the_wait_says_what_it_is_waiting_for(self):
        self.assertIn('first-run page pending', RUN)
        self.assertIn('first-run page finished', RUN)


if __name__ == '__main__':
    unittest.main()
