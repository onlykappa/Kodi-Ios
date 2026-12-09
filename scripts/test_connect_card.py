"""ISSUE-747: the Play on TV connecting card shows only once a TV was chosen, not while Apple's list is open."""
import os, sys, types, unittest
import xml.dom.minidom as minidom

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'migration', 'bundled-bootstrap')
sys.path[:0] = [ROOT, os.path.join(ROOT, 'resources', 'lib')]
import airplay_flow as flow  # noqa: E402


class Page(unittest.TestCase):
    def test_xml_parses_and_has_stop(self):
        xml = flow.card_page()
        minidom.parseString(xml.split('\n', 2)[2])
        self.assertIn('id="%d"' % flow.CARD_STOP, xml)

    def test_views(self):
        self.assertEqual(flow.card_view('connecting')['dot3'], '1')
        self.assertEqual(flow.card_view('opening')['dot2'], '')
        self.assertEqual(flow.card_view('ready', slow=True)['sub'], flow.SLOW_WORDS)
        self.assertEqual(flow.card_view('opening', tv='Den')['title'], 'Connecting to Den')
        d = flow.card_done(1452)
        self.assertEqual((d['sub'], d['done'], d['stop']), ('From 24:12', '1', ''))
        self.assertEqual(flow.card_done(3725)['sub'], 'From 1:02:05')

    def test_registered_in_skin(self):
        src = open(os.path.join(ROOT, 'resources', 'lib', 'pages.py')).read()
        self.assertIn("'1080i/IOSTVCard.xml':_airplay_flow().card_page()", src)


class Timing(unittest.TestCase):
    def make(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('cast_root', os.path.join(ROOT, 'cast.py'))
        cast = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cast)
        opened = []

        class X:
            LOGINFO, LOGWARNING = 1, 2
            def log(self, *a): pass
            def sleep(self, ms): pass
            def getCondVisibility(self, c): return True
        card = cast.ConnectCard(X(), types.SimpleNamespace(Window=lambda i: types.SimpleNamespace(setProperty=lambda *a: None)))
        card._open = lambda: (opened.append(1), setattr(card, 'win', types.SimpleNamespace(props={}, apply=lambda p: None, finish=lambda: None)),
                              setattr(card, 'shown_at', 0.0))[0]
        return card, opened

    def test_hidden_until_tv_chosen(self):
        card, opened = self.make()
        for g in ('opening', 'waiting_tv'):
            card.stage(g); card.progress(g, 3, 'ready')
        self.assertEqual(opened, [])
        card.done(10)           # never chosen: nothing to turn green
        card.stage('connecting')
        self.assertEqual(opened, [1])


if __name__ == '__main__':
    unittest.main()
