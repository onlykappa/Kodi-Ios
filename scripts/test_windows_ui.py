"""Windows Home staging must not modify iOS or silently use fixture routes."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('windows_home', ROOT / 'migration/windows/ui/home.py')
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)
spec = importlib.util.spec_from_file_location('windows_column', ROOT / 'migration/windows/ui/column.py')
column = importlib.util.module_from_spec(spec)
spec.loader.exec_module(column)


class DesktopHome(unittest.TestCase):
    def test_real_content_routes_are_default_and_fixture_is_explicit(self):
        real = ui.home_xml()
        self.assertNotIn('plugin.video.kodi.windows.preview', real)
        self.assertIn('plugin.video.kodi.ios.watch', real)
        self.assertIn('plugin.video.themoviedb.helper', real)
        fixture = ui.home_xml(True)
        self.assertIn('preview/?row=hero', fixture)
        self.assertIn('preview/?row=continue', fixture)
        self.assertIn('preview/?row=popular', fixture)
        ET.fromstring(real)
        ET.fromstring(fixture)

    def test_focus_targets_resolve_and_control_ids_are_unique(self):
        root = ET.fromstring(ui.home_xml())
        ids = [n.attrib['id'] for n in root.iter('control') if 'id' in n.attrib]
        self.assertEqual(len(ids), len(set(ids)))
        for name in ('onleft', 'onright', 'onup', 'ondown'):
            for n in root.iter(name):
                if n.text and n.text.isdecimal():
                    self.assertIn(n.text, ids)

    def test_staging_is_idempotent_and_preserves_portrait_files(self):
        with tempfile.TemporaryDirectory() as folder:
            skin = Path(folder)
            (skin / '1080i').mkdir()
            (skin / 'portrait').mkdir()
            portrait = skin / 'portrait/Home.xml'
            portrait.write_text('<window>iOS untouched</window>')
            (skin / 'extras/portrait').mkdir(parents=True)
            (skin / 'extras/portrait/white.png').touch()
            (skin / '1080i/Font.xml').write_text('<fonts><fontset id="Default"/></fonts>')
            (skin / '1080i/Home.xml').write_text('<window>original</window>')
            overlay = skin / '1080i/Custom_1182_Dialog_Topmenu_Overlay.xml'
            overlay.write_text('<window><visible>Window.IsVisible(Home) | Window.IsVisible(1101)</visible></window>')
            ui.install(skin)
            first = (skin / '1080i/Home.xml').read_bytes()
            ui.install(skin)
            self.assertEqual(first, (skin / '1080i/Home.xml').read_bytes())
            self.assertEqual(portrait.read_text(), '<window>iOS untouched</window>')
            self.assertEqual((skin / 'windows-original-Home.xml').read_text(), '<window>original</window>')
            fonts = ET.parse(skin / '1080i/Font.xml').findall('.//font/name')
            self.assertEqual(len(fonts), len(ui.FONTS))
            self.assertEqual(overlay.read_text().count('!Window.IsVisible(Home)'), 1)


def generated_library_status():
    """The shared generator's real Library Status page and fonts (read only)."""
    import sys, types
    sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
    import portrait, library_page
    files = library_page.files(types.SimpleNamespace(**vars(portrait)))
    return files['portrait/' + library_page.WINDOW].decode()


class DesktopColumn(unittest.TestCase):
    """Interim landscape placement of existing portrait pages (Library Status first). Fixture evidence only."""
    def test_wrapping_keeps_every_control_id_and_centres_one_group(self):
        original = generated_library_status()
        wrapped = column.wrap(original)
        self.assertEqual(column.control_ids(original), column.control_ids(wrapped))
        root = ET.fromstring(wrapped)
        groups = root.find('controls').findall('control')
        self.assertEqual(len(groups), 2)                       # backdrop, then the one column
        self.assertEqual(groups[1].findtext('left'), str((1920 - 1080) // 2))
        self.assertEqual(groups[1].findtext('width'), '1080')
        self.assertEqual(root.findtext('defaultcontrol'), ET.fromstring(original).findtext('defaultcontrol'))
        # The shared page reuses ids across mutually exclusive row variants; the wrapper must not change that.

    def test_install_adds_page_and_portrait_fonts_without_touching_portrait(self):
        page = generated_library_status()
        with tempfile.TemporaryDirectory() as folder:
            skin = Path(folder)
            (skin / '1080i').mkdir()
            (skin / 'portrait').mkdir()
            (skin / 'portrait/Font.xml').write_text('<fonts><fontset id="Default"><font><name>p_body</name><filename>Inter-Regular.ttf</filename><size>46</size></font>'
                                                    '<font><name>other</name><filename>x.ttf</filename><size>9</size></font></fontset></fonts>')
            (skin / 'portrait/IOSLibraryStatus.xml').write_text(page, encoding='utf-8')
            (skin / '1080i/Font.xml').write_text('<fonts><fontset id="Default"/><fontset id="Second"/></fonts>')
            before = (skin / 'portrait/IOSLibraryStatus.xml').read_bytes()
            self.assertEqual(column.install(skin), ['IOSLibraryStatus.xml'])
            first = (skin / '1080i/IOSLibraryStatus.xml').read_bytes()
            column.install(skin)
            self.assertEqual(first, (skin / '1080i/IOSLibraryStatus.xml').read_bytes())
            self.assertEqual(before, (skin / 'portrait/IOSLibraryStatus.xml').read_bytes())
            for fontset in ET.parse(skin / '1080i/Font.xml').getroot().findall('fontset'):
                self.assertEqual([f.findtext('name') for f in fontset.findall('font')], ['p_body'])

    def test_install_refuses_an_unstaged_skin(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                column.install(folder)

    def test_every_font_the_page_uses_is_a_portrait_font(self):
        import re
        used = set(re.findall(r'<font>(p_[a-z0-9_]+)</font>', generated_library_status()))
        self.assertTrue(used)
        self.assertTrue(all(name.startswith('p_') for name in used))


if __name__ == '__main__':
    unittest.main()
