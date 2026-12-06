"""DEC-103: the pill switches on the Accounts page (docs/design/debrid-choice-mockups.html): which signed-in service is used."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap'))
import accounts  # noqa: E402
import debrid_choice as dc  # noqa: E402
import debrid_pick  # noqa: E402


class Svc(object):
    def __init__(self, name):
        self.name = name


BOTH = [Svc('debrid'), Svc('torbox')]


class Choice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_is_alldebrid_only_when_both_signed_in(self):
        self.assertEqual([s.name for s in dc.apply(BOTH, self.p)], ['debrid'])

    def test_torbox_and_off(self):
        dc.write('torbox', self.p)
        self.assertEqual([s.name for s in dc.apply(BOTH, self.p)], ['torbox'])
        dc.write('off', self.p)
        self.assertEqual(dc.apply(BOTH, self.p), [])

    def test_one_service_is_always_in_use_whatever_is_saved(self):
        dc.write('off', self.p)
        self.assertEqual([s.name for s in dc.apply(BOTH[1:], self.p)], ['torbox'])
        self.assertEqual(dc.apply([], self.p), [])

    def test_no_profile_means_no_choice(self):
        self.assertEqual(dc.apply(BOTH, None), BOTH)       # a host test with no Kodi and no folder: nothing is filtered
        self.assertEqual(dc.read('/nonexistent-dir-x/y'), dc.DEFAULT)

    def test_garbage_in_the_file_falls_back_to_the_default(self):
        (Path(self.p) / dc.NAME).write_text('banana')
        self.assertEqual(dc.read(self.p), dc.DEFAULT)
        self.assertFalse(dc.write('banana', self.p))

    def test_taps(self):
        both = ['debrid', 'torbox']
        self.assertEqual(dc.after_tap('debrid', both, 'debrid'), 'off')
        self.assertEqual(dc.after_tap('debrid', both, 'off'), 'debrid')
        self.assertEqual(dc.after_tap('torbox', both, 'off'), 'torbox')
        self.assertEqual(dc.after_tap('torbox', both, 'debrid'), 'debrid')      # greyed: nothing happens
        self.assertEqual(dc.after_tap('debrid', ['debrid'], 'debrid'), 'debrid')  # one service: no pill

    def test_rows_and_notes_use_the_approved_words(self):
        both = ['debrid', 'torbox']
        r = dc.rows(both, 'debrid')
        self.assertEqual((r['debrid']['pill'], r['debrid']['sub']), ('on', 'Signed in · in use'))
        self.assertEqual((r['torbox']['pill'], r['torbox']['sub']), ('dim', 'Turn AllDebrid off to use'))
        r = dc.rows(both, 'torbox')
        self.assertEqual(r['debrid']['sub'], 'Turn TorBox off to use')
        r = dc.rows(both, 'off')
        self.assertEqual((r['debrid']['pill'], r['debrid']['sub']), ('off', 'Signed in · off'))
        self.assertEqual(dc.rows(['torbox'], 'debrid'), {'torbox': {'pill': '', 'sub': 'In use'}})
        self.assertEqual(dc.note(both, 'debrid'), ('✓ Streams and downloads use AllDebrid', 'ok'))
        self.assertEqual(dc.note(both, 'torbox'), ('✓ Streams and downloads use TorBox', 'ok'))
        self.assertEqual(dc.note(both, 'off'), ('Streams use peers. Downloads need a service.', 'grey'))
        self.assertEqual(dc.note(['torbox'], ''), ('✓ Streams and downloads use TorBox', 'ok'))
        self.assertEqual(dc.note([], ''), ('Streams use peers. Downloads need a service.', 'grey'))


def state(signed):
    return {'signed': signed, 'text': '', 'button': '', 'action': ''}


class Page(unittest.TestCase):
    def props(self, ad, tb, choice):
        states = [state(ad), state(tb), state(True), state(True)]
        return accounts.properties(states, 'Master user', '', (), choice)

    def test_board_1_to_6(self):
        p = self.props(True, True, 'debrid')
        self.assertEqual((p['acct.1.pill'], p['acct.2.pill'], p['acct.2.dim']), ('on', 'dim', 'true'))
        self.assertEqual(p['stream.note.ok'], '✓ Streams and downloads use AllDebrid')
        p = self.props(True, True, 'torbox')
        self.assertEqual((p['acct.1.pill'], p['acct.2.pill']), ('dim', 'on'))
        p = self.props(True, True, 'off')
        self.assertEqual((p['acct.1.pill'], p['acct.2.pill'], p['stream.note']), ('off', 'off', 'Streams use peers. Downloads need a service.'))
        self.assertEqual(p['stream.note.ok'], '')
        p = self.props(True, False, '')
        self.assertEqual((p['acct.1.pill'], p['acct.1.sub'], p['stream.add']), ('', 'In use', 'true'))
        p = self.props(False, True, 'off')                 # a stale 'off' does not matter with one service
        self.assertEqual((p['acct.2.sub'], p['stream.note.ok']), ('In use', '✓ Streams and downloads use TorBox'))
        p = self.props(False, False, '')
        self.assertEqual((p['stream.note'], p['stream.note.ok']), ('Streams use peers. Downloads need a service.', ''))


class Pool(unittest.TestCase):
    def test_the_drive_queue_adds_only_on_the_chosen_service_but_finds_either(self):
        def svc(name):
            return debrid_pick.Service(name, name, lambda: None, (), lambda e: '', lambda: False)
        pooled = debrid_pick.Pooled([svc('debrid'), svc('torbox')], allowed=['torbox'])
        self.assertEqual([s.name for s in pooled._first()], ['torbox'])
        self.assertEqual(pooled._by_tag('tb:5').name, 'torbox')       # a running TorBox job still finds TorBox
        self.assertEqual(pooled._by_tag('77').name, 'debrid')          # and an AllDebrid one AllDebrid
        self.assertEqual(debrid_pick.Pooled([svc('debrid')], allowed=[])._first(), [])


if __name__ == '__main__':
    unittest.main()
