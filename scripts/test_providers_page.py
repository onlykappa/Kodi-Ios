"""Settings > Providers page (providers_page.py): the words on its rows and the totals line come from stored results only."""
import os, sys, tempfile, time, unittest
ROOT = os.path.join(os.path.dirname(__file__), '..', 'migration', 'bundled-bootstrap')
sys.path.insert(0, ROOT)
import providers_page as pp
import own_providers as op
import own_sources as o

NOW = time.time()


def row(state, **rec):
    return {'key': 'x', 'name': 'X', 'off': state == 'off', 'state': state, 'check': state, 'record': dict(rec, at=int(NOW) - 30)}


class Page(unittest.TestCase):
    def test_nothing_checked_claims_nothing(self):
        listed = op.rows([e() for e in o.EXTRACTORS], tempfile.mkdtemp())
        text = pp.summary(listed, NOW)
        self.assertIn('0 working', text)
        self.assertIn('%d not checked' % len(o.EXTRACTORS), text)
        self.assertIn('Nothing has been checked yet', text)
        self.assertEqual(pp.line_of(listed[0], NOW), 'Not checked yet')

    def test_a_row_line_says_what_the_check_found(self):
        self.assertEqual(pp.line_of(row('working', playable=2, tried=2), NOW), '2 of 2 gave a stream')
        self.assertEqual(pp.line_of(row('listing', listed=40), NOW), '40 listed, none on now')
        self.assertEqual(pp.line_of(row('broken', on=3), NOW), '3 on now, no stream')

    def test_totals_line_counts_the_rows(self):
        text = pp.summary([row('working'), row('working'), row('blocked'), row('listing'), row('unchecked'), row('off')], NOW)
        self.assertTrue(text.startswith('6 providers: 2 working, 1 listed only, 1 need a look, 1 not checked, 1 off.'), text)

    def test_one_provider_is_singular(self):
        self.assertTrue(pp.summary([row('working')], NOW).startswith('1 provider: 1 working'))

    def test_row_positions_round_the_ends_only(self):
        self.assertEqual(pp.positions(1), ['only'])
        self.assertEqual(pp.positions(4), ['first', 'mid', 'mid', 'last'])

    def test_every_status_has_plain_words(self):
        for state in ('working', 'listing', 'broken', 'blocked', 'failed', 'unchecked', 'off'):
            self.assertIn(state, pp.LABELS)

    def test_the_page_is_reachable(self):
        self.assertIn("'providers_page'", open(os.path.join(ROOT, 'default.py')).read())
        self.assertIn('providers_page', open(os.path.join(ROOT, 'resources', 'lib', 'settings_page.py')).read())


if __name__ == '__main__':
    unittest.main()
