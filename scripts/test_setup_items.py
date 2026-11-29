"""Settings setup card (setup_items.py, setup_state.py, settings_page.setup_card; owner-approved docs/design/setup-items-in-settings-mockups.html)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOT = ROOT / 'migration/bundled-bootstrap'
sys.path.insert(0, str(BOOT / 'resources/lib'))
sys.path.insert(0, str(BOOT))
import native_notify as nn
import portrait
import setup_items as si
import setup_state as ss
import settings_page


def fresh():
    return {'alldebrid': si.TODO, 'drive': si.TODO, 'trakt': si.TODO, 'notify': si.TODO}


class Card(unittest.TestCase):
    def test_fresh_phone_lists_four_with_red_for_required(self):
        props = si.Tracker().update(fresh(), 0)
        self.assertEqual((props['KodiIOS.SetupV'], props['KodiIOS.SetupHead'], props['KodiIOS.SetupLeft'], props['KodiIOS.SetupDot']), ('4', 'Finish setting up', '4 left', 'true'))
        self.assertEqual([props['KodiIOS.Setup.%d.kind' % n] for n in (1, 2, 3, 4)], ['red', 'red', 'grey', 'grey'])
        self.assertEqual([props['KodiIOS.Setup.%d.tag' % n] for n in (1, 2)], ['REQUIRED', 'REQUIRED'])

    def test_nothing_to_do_is_no_card_and_no_dot(self):
        done = {k: si.DONE for k in fresh()}
        props = si.Tracker().update(done, 0)
        self.assertEqual((props['KodiIOS.SetupV'], props['KodiIOS.SetupDot'], props['KodiIOS.SetupCount']), ('', '', '0'))

    def test_a_finished_item_shows_done_for_five_seconds_then_leaves(self):
        t = si.Tracker()
        t.update(fresh(), 0)
        states = dict(fresh(), alldebrid=si.DONE)
        props = t.update(states, 10)
        self.assertEqual((props['KodiIOS.SetupV'], props['KodiIOS.Setup.1.kind'], props['KodiIOS.Setup.1.tag'], props['KodiIOS.SetupLeft']), ('4n', 'green', 'DONE ✓', '3 left'))
        self.assertEqual(props['KodiIOS.Setup.1.action'], '')   # a done row opens nothing
        self.assertTrue(t.waiting())
        props = t.update(states, 14.9)
        self.assertEqual(props['KodiIOS.SetupV'], '4n')
        props = t.update(states, 15)
        self.assertEqual((props['KodiIOS.SetupV'], props['KodiIOS.Setup.1.name']), ('3', 'Google Drive'))
        self.assertFalse(t.waiting())

    def test_last_item_done_says_all_done_and_hiding(self):
        t = si.Tracker()
        t.update({'alldebrid': si.DONE, 'drive': si.ATTENTION, 'trakt': si.DONE, 'notify': si.DONE}, 0)
        props = t.update({k: si.DONE for k in fresh()}, 1)
        self.assertEqual((props['KodiIOS.SetupHead'], props['KodiIOS.SetupLeft'], props['KodiIOS.SetupKind'], props['KodiIOS.SetupDot']), ('All done', 'hiding in 5s', 'green', ''))

    def test_expired_drive_is_a_yellow_card_of_its_own(self):
        props = si.Tracker().update({'alldebrid': si.DONE, 'drive': si.ATTENTION, 'trakt': si.DONE, 'notify': si.DONE}, 0)
        self.assertEqual((props['KodiIOS.SetupHead'], props['KodiIOS.SetupKind'], props['KodiIOS.Setup.1.tag'], props['KodiIOS.SetupDot']), ('Sign in needed', 'yellow', 'SIGN IN NEEDED', 'true'))

    def test_only_optional_items_left_means_no_dot(self):
        props = si.Tracker().update({'alldebrid': si.DONE, 'drive': si.DONE, 'trakt': si.TODO, 'notify': si.TODO}, 0)
        self.assertEqual((props['KodiIOS.SetupDot'], props['KodiIOS.SetupKind']), ('', 'grey'))

    def test_snoozed_optional_items_are_hidden_but_required_ones_stay(self):
        props = si.Tracker().update(fresh(), 0, snoozed={'trakt', 'alldebrid'})
        self.assertEqual(props['KodiIOS.SetupV'], '3')
        self.assertEqual([props['KodiIOS.Setup.%d.name' % n] for n in (1, 2, 3)], ['AllDebrid', 'Google Drive', 'Notifications'])

    def test_unknown_state_is_not_shown(self):
        props = si.Tracker().update(dict(fresh(), notify=si.UNKNOWN), 0)
        self.assertEqual(props['KodiIOS.SetupV'], '3')


class State(unittest.TestCase):
    def test_states_from_what_the_phone_holds(self):
        s = si.states_from(True, 'refused', False, nn.NOT_ASKED)
        self.assertEqual(s, {'alldebrid': si.DONE, 'drive': si.ATTENTION, 'trakt': si.TODO, 'notify': si.TODO})
        self.assertEqual(si.states_from(False, 'signed', True, nn.ALLOWED)['notify'], si.DONE)
        self.assertEqual(si.states_from(False, 'none', True, None)['notify'], si.UNKNOWN)   # no framework: no row

    def test_rig_sample_overrides(self):
        self.assertEqual(ss.sample_states('drive:attention; trakt:done,bogus:todo,notify:nope'), {'drive': si.ATTENTION, 'trakt': si.DONE})
        self.assertEqual(ss.snooze('trakt', 'notify'), 'notify,trakt')


class Page(unittest.TestCase):
    def test_every_variant_has_unique_ids_and_a_condition(self):
        ids = [settings_page.setup_id(v, k) for v, (n, _) in enumerate(settings_page.SETUP_VARIANTS) for k in range(1, n + 1)]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(set(ids) & {r[0] for g in settings_page.ROOT for r in g})

    def test_card_is_drawn_under_the_profile_and_before_the_groups(self):
        xml = settings_page.root_list(portrait)
        self.assertLess(xml.index('id="9101"'), xml.index('id="%d"' % settings_page.setup_id(0, 1)))
        self.assertLess(xml.index('id="%d"' % settings_page.setup_id(7, 4)), xml.index('id="9111"'))
        self.assertIn('Window(Home).Property(KodiIOS.SetupV)', xml)

    def test_navigation_enters_and_leaves_the_card(self):
        moves = settings_page.setup_moves(settings_page.nav(settings_page.root_ids()))
        down = dict((t, c) for c, t in moves[9101][1])
        self.assertIn(settings_page.setup_id(0, 1), down)
        self.assertEqual(moves[settings_page.setup_id(3, 1)][0], [('', 9101)])
        self.assertIn(9111, [t for _, t in moves[settings_page.setup_id(7, 4)][1]])
        self.assertIn(settings_page.setup_id(7, 4), [t for _, t in moves[9111][0]])

    def test_gear_shows_the_dot_while_something_is_required(self):
        self.assertIn('KodiIOS.SetupDot', portrait.gear(0, 0))


class DriveDialog(unittest.TestCase):
    def test_drive_sign_in_dialog_gets_remind_me_later(self):
        text = (ROOT / 'scripts/build_customized_ipa.py').read_text()
        self.assertIn('id=\\"1005\\"', text)
        self.assertIn('<label>Remind me later</label>', text)
        self.assertIn('control_id == 1005', text)


if __name__ == '__main__':
    unittest.main()
