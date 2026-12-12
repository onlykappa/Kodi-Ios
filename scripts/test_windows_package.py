"""Portable test package: contents, audit, repeatability. Fixture installation, not real Kodi."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import windows_initialize as win
import windows_package as pack


class Package(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name);self.install = base / 'Kodi';self.source = base / 'input';self.out = base / 'out'
        self.install.mkdir();self.source.mkdir()
        (self.install / 'kodi.exe').write_bytes(b'native fixture')
        (self.install / 'system').mkdir()
        (self.install / 'system/addon-manifest.xml').write_text('<addons/>')
        def addon(root, name, requires=''):
            folder = root / name;folder.mkdir(parents=True)
            (folder / 'addon.xml').write_text('<addon id="%s" version="3.0.0"><requires>%s</requires></addon>' % (name, requires))
        addon(self.install / 'addons', 'xbmc.python')
        addon(self.source, win.SKIN, '<import addon="xbmc.python" version="3.0.0"/>')
        (self.source / win.SKIN / '1080i').mkdir()
        (self.source / win.SKIN / '1080i/Home.xml').write_text('<window/>')

    def test_zip_has_launcher_profile_manifest_and_no_private_files(self):
        target, digest, count = pack.build(self.install, self.source, self.out)
        with zipfile.ZipFile(target) as z:
            names = z.namelist()
            prefix = pack.NAME + '/'
            for need in ('Start Reimagined.cmd', 'README-TEST.txt', 'PACKAGE-MANIFEST.json', 'kodi.exe', 'portable_data/userdata/guisettings.xml'):
                self.assertIn(prefix + need, names)
            manifest = json.loads(z.read(prefix + 'PACKAGE-MANIFEST.json'))
        self.assertFalse(manifest['accounts_included'])
        self.assertTrue(manifest['test_package'])
        self.assertTrue((self.out / (pack.NAME + '.zip.sha256')).read_text().startswith(digest))
        self.assertEqual(pack.audit(self.install), [])

    def test_the_prebaked_rows_are_allowed_and_other_account_data_is_not(self):
        """windows_prebake.py writes public lists and skin flags into the profile; any other addon_data file stays refused."""
        data = self.install / 'portable_data/userdata/addon_data'
        (data / 'plugin.video.kodi.ios.watch/listings').mkdir(parents=True)
        (data / 'plugin.video.kodi.ios.watch/listings/r1.json').write_text('{}')
        (data / 'skin.arctic.fuse.3').mkdir()
        (data / 'skin.arctic.fuse.3/settings.xml').write_text('<settings/>')
        self.assertEqual(pack.audit(self.install), [])
        (data / 'plugin.googledrive').mkdir()
        (data / 'plugin.googledrive/accounts.json').write_text('{}')
        self.assertEqual(len(pack.audit(self.install)), 1)

    def test_same_input_gives_same_bytes(self):
        a = pack.build(self.install, self.source, self.out / 'a')[1]
        b = pack.build(self.install, self.source, self.out / 'b')[1]
        self.assertEqual(a, b)

    def test_given_install_is_left_alone_and_logs_or_tokens_are_refused(self):
        pack.build(self.install, self.source, self.out)
        self.assertFalse((self.install / 'portable_data').exists())
        (self.install / 'kodi.log').write_text('private')
        with self.assertRaises(ValueError):
            pack.build(self.install, self.source, self.out / 'again')

    def test_public_seed_databases_in_addons_are_allowed_but_not_in_the_profile(self):
        base = Path(self.temp.name) / 'db'
        (base / 'addons/context.x').mkdir(parents=True);(base / 'addons/context.x/info.db').write_bytes(b'seed')
        self.assertEqual(pack.audit(base), [])
        (base / 'portable_data/userdata').mkdir(parents=True);(base / 'portable_data/userdata/watched.db').write_bytes(b'x')
        self.assertEqual(pack.audit(base), ['portable_data/userdata/watched.db'])

    def test_profile_account_data_is_refused(self):
        profile = Path(self.temp.name) / 'p'
        (profile / 'portable_data/userdata/addon_data/x').mkdir(parents=True)
        (profile / 'portable_data/userdata/addon_data/x/a.txt').write_text('t')
        self.assertTrue(pack.audit(profile))


if __name__ == '__main__':
    unittest.main()
