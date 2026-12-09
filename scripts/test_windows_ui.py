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


if __name__ == '__main__':
    unittest.main()
