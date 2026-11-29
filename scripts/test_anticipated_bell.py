"""The anticipated-episodes bell (mockup board G): only for shows with an episode to come, two switches per show, alerts that
never download, and the skin pieces (bell textures, show-page button, Library > Favourites)."""
import datetime
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / 'migration/bundled-bootstrap/resources/lib'
sys.path.insert(0, str(LIB))
import anticipated as bell
import episode_watch as watch

TODAY = datetime.date(2026, 11, 14)


def stamp(day):
    return datetime.datetime.fromisoformat(day + 'T12:00:00').replace(tzinfo=datetime.timezone.utc).timestamp()


class Upcoming(unittest.TestCase):
    def test_next_episode_to_air_gives_the_bell(self):
        info = bell.upcoming({'next_episode_to_air': {'season_number': 5, 'episode_number': 1, 'air_date': '2026-11-21'}}, TODAY)
        self.assertEqual(info, {'season': 5, 'episode': 1, 'date': '2026-11-21'})
        self.assertEqual(bell.label(info), 'Next: Season 5 · Episode 1 · Sat 21 Nov')

    def test_an_announced_season_counts_as_its_first_episode(self):
        info = bell.upcoming({'seasons': [{'season_number': 1, 'air_date': '2020-01-01'}, {'season_number': 2, 'air_date': '2027-02-01'}]}, TODAY)
        self.assertEqual((info['season'], info['episode']), (2, 1))

    def test_no_bell_without_an_episode_to_come(self):
        for details in ({}, None, {'next_episode_to_air': None}, {'next_episode_to_air': {'season_number': 1, 'episode_number': 2, 'air_date': '2026-11-01'}},
                        {'next_episode_to_air': {'season_number': 1, 'episode_number': 2, 'air_date': None}},
                        {'seasons': [{'season_number': 0, 'air_date': '2027-01-01'}]}, {'status': 'Ended', 'seasons': [{'season_number': 1, 'air_date': '2010-01-01'}]}):
            self.assertIsNone(bell.upcoming(details, TODAY), details)

    def test_lookups_are_kept_for_six_hours(self):
        calls, now = [], [1000.0]
        lookup = bell.Lookup('k', clock=lambda: now[0], fetch=lambda t: calls.append(t) or {'next_episode_to_air': {
            'season_number': 2, 'episode_number': 3, 'air_date': '2999-01-01'}})
        lookup.upcoming('5')
        lookup.upcoming('5')
        self.assertEqual(calls, ['5'])
        now[0] += bell.TTL + 1
        lookup.upcoming('5')
        self.assertEqual(calls, ['5', '5'])


class Switches(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.profile = self.tmp.name
        self.info = {'season': 5, 'episode': 1, 'date': '2026-11-21'}

    def test_everything_starts_off_and_the_sheet_says_so(self):
        state = bell.switches(self.profile, '99')
        self.assertEqual(state, {'alert': False, 'auto': False, 'on': False})
        self.assertEqual([r['switch'] for r in bell.rows(state)], [False, False])     # G3: real switches, no On/Off tag
        on = bell.rows({'alert': True, 'auto': False, 'on': True})
        self.assertEqual([r['switch'] for r in on], [True, False])
        self.assertNotIn('tag', on[0])

    def test_the_sheet_draws_switches_and_a_done_button(self):
        """ISSUE-306: G3 as approved: the rows end in a switch (green track, white knob) and the bottom button says Done."""
        import choice_sheet
        sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
        props = choice_sheet.properties({'heading': 'New episodes', 'rows': bell.rows({'alert': True, 'auto': False, 'on': True}),
                                         'button': 'Done'})
        self.assertEqual((props['row.1.switch'], props['row.2.switch'], props['button']), ('on', 'off', 'Done'))
        self.assertEqual(choice_sheet.properties({'rows': [{'label': 'x'}]})['row.1.switch'], '')      # other sheets: chevron
        self.assertEqual(choice_sheet.properties({'rows': [{'label': 'x'}]})['button'], 'Cancel')
        import portrait
        xml = choice_sheet.page(portrait) if hasattr(choice_sheet, 'page') else ''
        source = (ROOT / 'migration/bundled-bootstrap/resources/lib/choice_sheet.py').read_text()
        self.assertIn('def chevron_or_switch', source)
        self.assertIn("is_(k + 'switch', 'on')", source)
        self.assertTrue(xml == '' or 'Window().Property(button)' in xml)

    def test_a_switch_flips_in_place_and_done_closes(self):
        """The sheet stays open while a switch flips (the page's script flips and saves it); only Done closes it."""
        import choice_sheet
        flips, closed = [], []

        class Window:
            def __init__(self, *a):
                self.p, self.answer = {}, -1
            def setProperty(self, k, v):
                self.p[k] = v
            def setFocusId(self, i):
                pass
            def close(self):
                closed.append(True)
            def doModal(self):
                self.onInit()
                self.onClick(choice_sheet.ROW0)             # tap Alert me
                assert not closed and self.p['row.1.switch'] == 'on', (closed, self.p)
                self.onClick(choice_sheet.ROW0 + 1)         # tap Add to downloads
                assert not closed and self.p['row.2.switch'] == 'on'
                self.onClick(choice_sheet.CANCEL)           # Done
        xbmcgui = type('X', (), {'WindowXMLDialog': Window})
        choice_sheet.choose({'rows': bell.rows({'alert': False, 'auto': False, 'on': False}), 'button': 'Done'},
                            xbmcgui=xbmcgui, xbmc=object(), toggle=lambda i: flips.append(i) or True)
        self.assertEqual(flips, [0, 1])
        self.assertEqual(closed, [True])

    def test_alert_alone_follows_the_show_without_downloading(self):
        state = bell.flip(self.profile, '99', 'Show', 'alert', self.info, now=stamp('2026-11-14'))
        self.assertEqual(state, {'alert': True, 'auto': False, 'on': True})
        saved = watch.load(self.profile)['shows']['99']
        self.assertEqual((saved['floor'], saved['auto'], saved['alert']), ([5, 1], False, True))

    def test_both_off_again_stops_following_the_show(self):
        bell.flip(self.profile, '99', 'Show', 'alert', self.info)
        state = bell.flip(self.profile, '99', 'Show', 'alert', self.info)
        self.assertFalse(state['on'])
        self.assertNotIn('99', watch.load(self.profile)['shows'])

    def test_a_show_followed_before_the_bell_keeps_downloading_and_has_no_alert(self):
        watch.register(self.profile, '99', 'Show', 1, 1, {'quality': '1080p'})
        self.assertEqual(bell.switches(self.profile, '99'), {'alert': False, 'auto': True, 'on': True})

    def test_turning_downloads_on_later_starts_from_then_not_from_old_episodes(self):
        bell.flip(self.profile, '99', 'Show', 'alert', self.info, now=100)
        bell.flip(self.profile, '99', 'Show', 'auto', self.info, preference={'quality': '4k'}, now=500)
        saved = watch.load(self.profile)['shows']['99']
        self.assertEqual((saved['since'], saved['auto'], saved['alert'], saved['preference']['quality']), (500, True, True, '4k'))

    def test_alert_text(self):
        title, text = bell.alert_text({'title': 'Black Clover'}, {'season_number': 5, 'episode_number': 1, 'name': 'The Return'})
        self.assertEqual(title, 'Black Clover')
        self.assertEqual(text, 'Season 5 · Episode 1 (The Return) is out now.')
        self.assertEqual(bell.alert_text({'title': 'X'}, {'season_number': 1, 'episode_number': 2, 'name': 'Episode 2'})[1],
                         'Season 1 · Episode 2 is out now.')


class Sweeping(unittest.TestCase):
    """The alert and the download are separate: alert-only never searches, and an alert is sent once."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.profile = self.tmp.name
        self.now = stamp('2026-11-14')
        self.alerts, self.downloads = [], []
        self.rows = [{'season_number': 5, 'episode_number': 1, 'name': 'One', 'air_date': '2026-11-21'}]

    def sweep(self, **kwargs):
        args = dict(get_show=lambda ident: {'id': int(ident), 'seasons': [{'season_number': 5, 'air_date': '2026-11-21'}]},
                    get_season=lambda *a: {'episodes': [dict(r) for r in self.rows]}, existing=lambda s, r: False,
                    download=lambda s, r: self.downloads.append(r['episode_number']) or True, clock=lambda: self.now,
                    notify=lambda s, r: self.alerts.append(r['episode_number']) or True)
        args.update(kwargs)
        return watch.sweep(self.profile, **args)

    def test_alert_only_tells_you_once_and_never_downloads(self):
        watch.set_option(self.profile, '99', 'Show', 'alert', True, floor=(5, 1), now=self.now)
        self.assertEqual(self.sweep(), 0)
        self.assertEqual((self.alerts, self.downloads), ([], []))            # not out yet
        self.now = stamp('2026-11-21')
        self.sweep()
        self.now += watch.COOLDOWN + 1
        self.sweep()
        self.assertEqual((self.alerts, self.downloads), ([1], []))
        self.assertTrue(watch.load(self.profile)['shows']['99']['episodes']['5:1']['alerted'])

    def test_alert_and_download_together_do_both_once(self):
        watch.set_option(self.profile, '99', 'Show', 'alert', True, floor=(5, 1), now=self.now)
        watch.set_option(self.profile, '99', 'Show', 'auto', True, floor=(5, 1), preference={'quality': '1080p'}, now=self.now)
        self.now = stamp('2026-11-21')
        self.assertEqual(self.sweep(), 1)
        self.now += watch.COOLDOWN + 1
        self.sweep()
        self.assertEqual((self.alerts, self.downloads), ([1], [1]))
        self.assertEqual(watch.load(self.profile)['shows']['99']['episodes']['5:1']['status'], 'queued')

    def test_downloads_switched_off_in_settings_still_alerts_but_does_not_search(self):
        watch.set_option(self.profile, '99', 'Show', 'alert', True, floor=(5, 1), now=self.now)
        watch.set_option(self.profile, '99', 'Show', 'auto', True, floor=(5, 1), preference={'quality': '1080p'}, now=self.now)
        self.now = stamp('2026-11-21')
        self.sweep(auto_allowed=False)
        self.assertEqual((self.alerts, self.downloads), ([1], []))

    def test_a_notification_that_fails_is_tried_again_next_time(self):
        watch.set_option(self.profile, '99', 'Show', 'alert', True, floor=(5, 1), now=self.now)
        self.now = stamp('2026-11-21')
        self.sweep(notify=lambda s, r: False)
        self.assertEqual(self.alerts, [])
        self.now += watch.COOLDOWN + 1
        self.sweep()
        self.assertEqual(self.alerts, [1])


class Skin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import portrait
        cls.p = portrait

    def test_bell_textures_exist(self):
        glyphs = self.p.header_glyphs()
        for name in self.p.BELL_TEXTURES:
            self.assertTrue(glyphs[name].startswith(b'\x89PNG'), name)

    def test_bell_button_is_hidden_unless_the_open_show_has_upcoming_episodes(self):
        xml = self.p.bell_button()
        self.assertIn('id="9004"', xml)
        self.assertIn('Container.Content(seasons)', xml)
        self.assertIn('KodiIOS.Bell.Tmdb', xml)
        self.assertIn('Container(50).ListItem.Property(tvshow.tmdb_id)', xml)
        self.assertIn('anticipated_bell', xml)
        # off a little quieter, on at full strength: the glossy gold bell
        for name in self.p.BELL_TEXTURES:
            self.assertIn(name, xml)

    def test_the_hit_area_is_the_navigation_buttons(self):
        self.assertIn('<width>%d</width><height>%d</height><texturefocus />' % (self.p.NAV_TOUCH, self.p.NAV_TOUCH), self.p.bell_button())

    def test_library_has_a_favourites_row(self):
        names = [n for n, icon, action in self.p.LIBRARY]
        self.assertEqual(names, ['Movies', 'TV Shows', 'Sports', 'Favourites'])   # DEC-054: Sports sits between TV Shows and Favourites

    def test_season_sheet_has_only_two_choices(self):
        source = (ROOT / 'migration/bundled-bootstrap/download.py').read_text()
        self.assertNotIn('Follow new episodes', source)
        self.assertIn('Full season', source)
        self.assertIn('Choose episodes', source)

    def test_bell_page_is_routable(self):
        source = (ROOT / 'migration/bundled-bootstrap/default.py').read_text()
        for page in ('anticipated_bell', 'favourites_import_page'):
            self.assertIn("'%s'" % page, source)



class UpcomingSheet(unittest.TestCase):
    """The bell's sheet of 2026-11-29 (owner-approved mockup): the upcoming episodes, the two switches, and the red dot."""
    TODAY = __import__('datetime').date(2026, 11, 29)
    DETAILS = {'next_episode_to_air': {'season_number': 3, 'episode_number': 1, 'air_date': '2026-12-05'}, 'seasons': [{'season_number': 3, 'air_date': '2026-12-05'}]}

    def season(self, n):
        return {'episodes': [{'episode_number': i, 'name': 'Episode 2' if i == 2 else 'Name %d' % i, 'air_date': (__import__('datetime').date(2026, 12, 5) + __import__('datetime').timedelta(days=7 * (i - 1))).isoformat()} for i in range(1, 10)] + [{'episode_number': 0, 'air_date': '2026-11-01'}]}

    def test_the_episodes_still_to_come_soonest_first_never_more_than_six(self):
        got = bell.ahead(self.DETAILS, self.season, self.TODAY)
        self.assertEqual(len(got), bell.MAX_AHEAD); self.assertEqual((got[0]['season'], got[0]['episode'], got[0]['date']), (3, 1, '2026-12-05'))
        self.assertEqual([e['date'] for e in got], sorted(e['date'] for e in got))

    def test_a_season_with_only_a_date_counts_as_its_first_episode_and_a_failed_read_keeps_the_next(self):
        def boom(n): raise OSError('x')
        self.assertEqual([(e['season'], e['episode']) for e in bell.ahead(self.DETAILS, boom, self.TODAY)], [(3, 1)])
        self.assertEqual(bell.ahead({}, boom, self.TODAY), []); self.assertEqual(bell.ahead(None, boom, self.TODAY), [])

    def test_rows_say_how_soon_and_what_each_episode_is(self):
        rows = bell.sheet_rows(bell.ahead(self.DETAILS, self.season, self.TODAY), self.TODAY)
        self.assertEqual((rows[0]['day'], rows[0]['month'], rows[0]['title'], rows[0]['chip'], rows[0]['soon']), ('05', 'DEC', 'Season 3 \u00b7 Episode 1', 'in 6 days', 'true'))
        self.assertEqual(rows[0]['sub'], 'Saturday \u00b7 Name 1'); self.assertEqual(rows[1]['sub'], 'Saturday')      # a title "Episode 2" is no name
        self.assertEqual(rows[1]['soon'], ''); self.assertEqual((bell.in_days(self.TODAY, self.TODAY), bell.in_days(self.TODAY.replace(day=30), self.TODAY)), ('today', 'tomorrow'))

    def test_the_sheet_window_has_the_list_the_switches_and_the_scroll_hint(self):
        import pages, xml.etree.ElementTree as ET
        xml = pages.bell_sheet(self.p); root = ET.fromstring(xml)
        for ident in (pages.BELL_LIST, pages.BELL_ALERT, pages.BELL_AUTO, pages.BELL_DONE):
            self.assertIsNotNone(root.find(".//control[@id='%d']" % ident), ident)
        self.assertIn('Container(%d).HasNext' % pages.BELL_LIST, xml); self.assertIn('pill_56.png', xml)
        self.assertIn(pages.BELL_SHEET, pages.HANDMADE)

    def setUp(self):
        sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap'))
        import portrait
        self.p = portrait

    def test_the_script_props_and_the_dot(self):
        import anticipated_bell as sheet
        got = sheet.props('Severance', {}, {'alert': True, 'auto': False, 'on': True}, [1])
        self.assertEqual((got['title'], got['alert'], got['auto'], got['rows'], got['sub']), ('Severance', 'on', 'off', 'true', 'Upcoming episodes'))
        self.assertEqual(sheet.props('X', {}, {'alert': False, 'auto': False, 'on': False}, [])['sub'], 'No new episodes announced')
        xml = self.p.bell_button(); self.assertIn('KodiIOS.Bell.Dot', xml); self.assertIn(self.p.BELL_RED, xml); self.assertIn('bell_gold.png', xml); self.assertNotIn('!!', xml)
        self.assertEqual(bell.PROP_DOT, 'KodiIOS.Bell.Dot')


class WaitingSeason(unittest.TestCase):
    """A season announced with no date or episode yet (owner-approved mockup docs/design/season-announced-mockups.html, 2026-11-29)."""
    TODAY = datetime.date(2026, 11, 15)
    SHOW = {'status': 'Returning Series', 'seasons': [{'season_number': 1, 'air_date': '2022-01-01'}, {'season_number': 2, 'air_date': '2024-11-09'}, {'season_number': 3, 'air_date': None}]}

    def test_an_undated_season_after_the_aired_ones_is_waiting(self):
        self.assertEqual(bell.waiting(self.SHOW, self.TODAY), {'season': 3})
        self.assertIsNone(bell.upcoming(self.SHOW, self.TODAY))

    def test_a_dated_season_is_upcoming_not_waiting(self):
        dated = dict(self.SHOW, seasons=self.SHOW['seasons'][:2] + [{'season_number': 3, 'air_date': '2027-03-14'}])
        self.assertIsNone(bell.waiting(dated, self.TODAY)); self.assertEqual(bell.upcoming(dated, self.TODAY)['season'], 3)

    def test_ended_shows_and_junk_never_wait(self):
        for details in (None, {}, dict(self.SHOW, status='Ended'), dict(self.SHOW, status='Canceled'),
                        {'status': 'Returning Series', 'seasons': [{'season_number': 0, 'air_date': None}]},
                        {'status': 'Returning Series', 'seasons': [{'season_number': 1, 'air_date': '2022-01-01'}]}):
            self.assertIsNone(bell.waiting(details, self.TODAY), details)

    def test_an_undated_next_episode_is_waiting(self):
        self.assertEqual(bell.waiting({'status': 'Returning Series', 'next_episode_to_air': {'season_number': 4, 'episode_number': 1, 'air_date': None}, 'seasons': []}, self.TODAY), {'season': 4})

    def test_texts_and_label(self):
        self.assertEqual(bell.waiting_label({'season': 3}), 'Season 3 announced \u00b7 Date to be announced')
        self.assertEqual(bell.waiting_texts({'season': 3})[0], 'Season 3 is announced')

    def test_a_date_with_no_episode_list_is_a_premiere_row(self):
        details = {'seasons': [{'season_number': 3, 'air_date': '2027-03-14'}]}
        got = bell.ahead(details, lambda n: {'episodes': []}, self.TODAY)
        self.assertTrue(got[0]['premiere'])
        row = bell.sheet_rows(got, self.TODAY)[0]
        self.assertEqual((row['title'], row['sub'], row['day'], row['month']), ('Season 3 premieres', 'Episode list not out yet', '14', 'MAR'))

    def test_the_lookup_reports_waiting_and_the_service_gives_the_bell_no_dot(self):
        lookup = bell.Lookup('k', fetch=lambda t: self.SHOW, fetch_season=lambda t, n: {})
        self.assertEqual(lookup.waiting('9', self.TODAY), {'season': 3})
        props = {}
        class Win:
            setProperty = lambda s, k, v: props.__setitem__(k, v)
            clearProperty = lambda s, k: props.pop(k, None)
        class Mon:
            n = 0
            def waitForAbort(self, t):
                Mon.n += 1; return Mon.n > 2
        info = {'Container(50).ListItem.Property(tvshow.tmdb_id)': '9', 'Container.Content': 'seasons'}
        import tempfile
        with tempfile.TemporaryDirectory() as profile:
            orig = bell.Lookup; bell.Lookup = lambda key: lookup
            try:
                bell.bell_service(Mon(), profile, Win(), lambda k: info.get(k, ''), lambda: 'key')
            finally:
                bell.Lookup = orig
        self.assertEqual(props.get(bell.PROP_TMDB), '9'); self.assertNotIn(bell.PROP_DOT, props)
        self.assertEqual(props.get(bell.PROP_NEXT), 'Season 3 announced \u00b7 Date to be announced'); self.assertEqual(props.get(bell.PROP_WAIT), 'true')

    def test_alert_text_for_a_season_that_got_a_date(self):
        title, text = bell.alert_text({'title': 'Arcane'}, {'season_number': 3, 'air_date': '2027-03-14', 'dated': True})
        self.assertEqual((title, text), ('Arcane', 'Season 3 has a date: Sun 14 Mar.'))

    def test_the_waiting_sheet(self):
        import portrait, pages, xml.etree.ElementTree as ET
        xml = pages.bell_sheet(portrait, True); root = ET.fromstring(xml)
        self.assertIsNone(root.find(".//control[@id='%d']" % pages.BELL_LIST))
        for ident in (pages.BELL_ALERT, pages.BELL_AUTO, pages.BELL_DONE):
            self.assertIsNotNone(root.find(".//control[@id='%d']" % ident), ident)
        self.assertIn('waittitle', xml); self.assertIn(pages.BELL_WAITING, pages.HANDMADE)
        self.assertLess(len(xml), len(pages.bell_sheet(portrait)))

    def test_the_sheet_props_carry_the_card(self):
        import anticipated_bell as sheet
        got = sheet.props('Arcane', None, {'alert': False, 'auto': False, 'on': False}, [], {'season': 3})
        self.assertEqual((got['sub'], got['rows'], got['waittitle']), ('Upcoming episodes', '', 'Season 3 is announced'))

    def test_following_a_waiting_season_alerts_when_it_gets_a_date(self):
        import tempfile, episode_watch as watch
        with tempfile.TemporaryDirectory() as profile:
            bell.flip(profile, '9', 'Arcane', 'alert', {'season': 3, 'episode': 1}, now=1000, waiting=True)
            self.assertEqual(watch.load(profile)['shows']['9']['waiting'], 3)
            sent = []
            details = {'id': 9, 'status': 'Returning Series', 'seasons': [{'season_number': 3, 'air_date': '2027-03-14'}], 'next_episode_to_air': None}
            watch.sweep(profile, lambda i: details, lambda i, n: {'episodes': []}, lambda s, r: False, lambda s, r: 'queued',
                        clock=lambda: 5000.0, notify=lambda show, row: sent.append(row) or True)
            self.assertEqual([(r['season_number'], r.get('dated')) for r in sent], [(3, True)])
            self.assertNotIn('waiting', watch.load(profile)['shows']['9'])


class NextLine(unittest.TestCase):
    """The line under Download (the approved bell mockup, built 2026-11-29)."""
    def test_the_line_is_in_the_show_header_between_download_and_the_plot(self):
        import portrait as p, xml.etree.ElementTree as ET
        header = p.show_header('50'); ET.fromstring('<w>%s</w>' % header)
        self.assertIn('KodiIOS.Bell.Next', header); self.assertIn('id="9006"', header)
        self.assertLess(header.index('id="9003"'), header.index('id="9006"')); self.assertLess(header.index('id="9006"'), header.index('Portrait_Show_Plot'))

    def test_it_follows_the_bell_and_opens_its_sheet(self):
        import portrait as p
        line = p.next_line()
        self.assertIn(p.bell_shown(), line); self.assertIn('anticipated_bell', line); self.assertIn('KodiIOS.Bell.Wait', line); self.assertIn(p.BELL_GOLD, line)
        self.assertGreaterEqual(int(line.split('id="9006"')[1].split('<height>')[1].split('<')[0]), 118)

    def test_the_wait_flag_is_set_and_cleared(self):
        lookup = bell.Lookup('k', fetch=lambda t: {'status': 'Returning Series', 'next_episode_to_air': {'season_number': 3, 'episode_number': 1, 'air_date': '2999-01-01'}, 'seasons': []}, fetch_season=lambda t, n: {})
        props = {}
        class Win:
            setProperty = lambda s, k, v: props.__setitem__(k, v)
            clearProperty = lambda s, k: props.pop(k, None)
        class Mon:
            n = 0
            def waitForAbort(self, t):
                Mon.n += 1; return Mon.n > 2
        info = {'Container(50).ListItem.Property(tvshow.tmdb_id)': '9', 'Container.Content': 'seasons'}
        import tempfile
        with tempfile.TemporaryDirectory() as profile:
            orig = bell.Lookup; bell.Lookup = lambda key: lookup
            try:
                bell.bell_service(Mon(), profile, Win(), lambda k: info.get(k, ''), lambda: 'key')
            finally:
                bell.Lookup = orig
        self.assertTrue(props[bell.PROP_NEXT].startswith('Next: Season 3')); self.assertNotIn(bell.PROP_WAIT, props)


if __name__ == '__main__':
    unittest.main()
