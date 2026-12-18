import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'migration/windows'
sys.path.insert(0, str(root / 'service.kodi.windows.bootstrap'))
import tab_art  # noqa: E402

HOME = ('<control type="list" id="14000"><itemlayout width="1" height="1" /><focusedlayout width="1" height="1" /></control>'
        '<control type="list" id="15001"><itemlayout><control type="image"><texture>$INFO[ListItem.Art(landscape)]</texture></control>'
        '<control type="image"><texture>$INFO[ListItem.Art(fanart)]</texture></control><control type="image"><texture>$INFO[ListItem.Art(poster)]</texture></control>'
        '</itemlayout><focusedlayout /></control>'
        '<control type="list" id="15002"><itemlayout><control type="image"><texture>$INFO[ListItem.Art(poster)]</texture></control></itemlayout><focusedlayout /></control>'
        '<control type="list" id="25001"><itemlayout><control type="image"><texture>$INFO[ListItem.Art(poster)]</texture></control></itemlayout><focusedlayout /></control>')


class Fake:
    def __init__(self, marks=('movies', 'tv'), home=True, video=False, dialog=False, updating=(), items=None):
        self.marks, self.home, self.video, self.dialog, self.updating = set(marks), home, video, dialog, set(updating)
        self.items = items if items is not None else {
            14000: [{'fanart': 'https://img/h%d.jpg' % i} for i in range(8)],
            15001: [{'landscape': 'https://img/l1.jpg', 'fanart': 'https://img/f1.jpg'}, {'fanart': 'https://img/f2.jpg', 'poster': 'https://img/p2.jpg'}, {'poster': 'https://img/p3.jpg'}],
            15002: [{'poster': 'https://img/m%d.jpg' % i} for i in range(14)],
            25001: [{'poster': 'https://img/t1.jpg'}, {'poster': 'special://skin/none.png'}, {}],
        }

    def getCondVisibility(self, name):
        if name == 'Window.IsActive(home) + !Player.HasVideo + !System.HasActiveModalDialog':
            return self.home and not self.video and not self.dialog
        if name.startswith('Container(') and name.endswith('.IsUpdating'):
            return int(name[10:name.index(')')]) in self.updating
        return False

    def getInfoLabel(self, name):
        for tab in ('movies', 'tv'):
            if name == tab_art.SEEN % tab:
                return '1' if tab in self.marks else ''
        if name.endswith('.NumItems'):
            return str(len(self.items.get(int(name[10:name.index(')')]), [])))
        if '.ListItemAbsolute(' in name:
            ident = int(name[10:name.index(')')])
            index = int(name.split('ListItemAbsolute(')[1].split(')')[0])
            kind = name.split('.Art(')[1].rstrip(')')
            return self.items.get(ident, [])[index].get(kind, '')
        return ''


class Monitor:
    def __init__(self, fake, steps=60, during=None):
        self.fake, self.steps, self.during, self.waited = fake, steps, during, 0

    def abortRequested(self):
        return self.steps <= 0

    def waitForAbort(self, seconds):
        self.waited += seconds
        self.steps -= 1
        if self.during:self.during(self)
        return self.steps <= 0


class Opened:
    def __init__(self):
        self.paths = []

    def __call__(self, path):
        self.paths.append(path)
        return self

    def close(self):
        pass


class TabArt(unittest.TestCase):
    def test_rows_are_read_from_the_skin_wide_or_poster(self):
        self.assertEqual(tab_art.row_kinds(HOME), {15001: 'wide', 15002: 'poster', 25001: 'poster'})

    def test_the_picture_each_row_draws(self):
        self.assertEqual(tab_art.pick({'landscape': 'L', 'fanart': 'F', 'poster': 'P'}, 'wide'), 'L')
        self.assertEqual(tab_art.pick({'fanart': 'F', 'poster': 'P'}, 'wide'), 'F')
        self.assertEqual(tab_art.pick({'poster': 'P'}, 'wide'), 'P')
        self.assertEqual(tab_art.pick({'fanart': 'F', 'poster': 'P'}, 'poster'), 'P')
        self.assertEqual(tab_art.pick({'fanart': 'F', 'poster': 'P'}, 'hero'), 'F')

    def test_the_image_address_is_kodis_cached_form(self):
        self.assertEqual(tab_art.cache_path('https://image.tmdb.org/t/p/w500/a b.jpg'), 'image://https%3A%2F%2Fimage.tmdb.org%2Ft%2Fp%2Fw500%2Fa%20b.jpg/')

    def test_wanted_follows_the_page_order_with_limits_and_only_web_addresses(self):
        urls = [u for _, u in tab_art.wanted(Fake(), tab_art.row_kinds(HOME))]
        self.assertEqual(urls[:5], ['https://img/h%d.jpg' % i for i in range(5)])      # the hero: its first five
        self.assertEqual(urls[5:8], ['https://img/l1.jpg', 'https://img/f2.jpg', 'https://img/p3.jpg'])
        self.assertEqual(urls[8:18], ['https://img/m%d.jpg' % i for i in range(10)])    # a row: its first ten
        self.assertEqual(urls[18:], ['https://img/t1.jpg'])                             # no special:// and no empty art

    def test_a_tab_whose_rows_are_not_loaded_or_still_updating_waits(self):
        self.assertEqual([t for t, _ in tab_art.wanted(Fake(marks=('tv',)), tab_art.row_kinds(HOME))], ['tv'])
        self.assertEqual([t for t, _ in tab_art.wanted(Fake(updating=(15002,)), tab_art.row_kinds(HOME))], ['tv'])

    def run_with(self, fake, steps=60, during=None, clock=None):
        import tempfile
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / 'Home.xml'
        path.write_text(HOME, encoding='utf-8')
        opened, logs, monitor = Opened(), [], Monitor(fake, steps, during)
        vfs = type('V', (), {'File': opened})
        tick = [0.0]

        def now():
            tick[0] += 1.0
            return tick[0]
        tab_art.run(fake, vfs, monitor, str(path), logs.append, clock=clock or now)
        return opened.paths, logs

    def test_warms_every_picture_once_after_home_is_quiet_and_says_so(self):
        paths, logs = self.run_with(Fake())
        self.assertEqual(len(paths), 19)
        self.assertEqual(len(set(paths)), 19)
        self.assertTrue(all(p.startswith('image://https%3A%2F%2Fimg%2F') for p in paths))
        self.assertEqual(sorted(l.split(',')[0] for l in logs), ['Kodi Windows tab pictures: movies', 'Kodi Windows tab pictures: tv'])

    def test_nothing_while_a_video_plays_or_a_dialog_is_open_or_home_is_not_on_top(self):
        for fake in (Fake(video=True), Fake(dialog=True), Fake(home=False)):
            paths, logs = self.run_with(fake)
            self.assertEqual(paths, [])

    def test_it_stops_at_once_when_a_video_starts(self):
        fake = Fake()

        def start_video(monitor):
            if len(seen) >= 3:fake.video = True
        seen = []
        original = Opened.__call__

        def record(self_, path):
            seen.append(path)
            return original(self_, path)
        Opened.__call__ = record
        self.addCleanup(setattr, Opened, '__call__', original)
        paths, _ = self.run_with(fake, during=start_video)
        self.assertEqual(len(paths), 3)

    def test_a_session_stops_at_the_cap(self):
        many = {15002: [{'poster': 'https://img/x%d.jpg' % i} for i in range(400)]}
        old = tab_art.PER_ROW
        tab_art.PER_ROW = 400
        self.addCleanup(setattr, tab_art, 'PER_ROW', old)
        wanted = tab_art.wanted
        tab_art.wanted = lambda xbmc, kinds: wanted(xbmc, kinds, per_row=400)
        self.addCleanup(setattr, tab_art, 'wanted', wanted)
        paths, logs = self.run_with(Fake(items=many), steps=1000)
        self.assertEqual(len(paths), tab_art.CAP)
        self.assertIn('Kodi Windows tab pictures: stopped at %d pictures' % tab_art.CAP, logs)

    def test_the_service_starts_it_after_the_tab_rows(self):
        text = (root / 'service.kodi.windows.bootstrap/service.py').read_text(encoding='utf-8')
        self.assertIn('tab_art.run', text)
        self.assertLess(text.index('tab_rows.run'), text.index('tab_art.run'))


if __name__ == '__main__':
    unittest.main()
