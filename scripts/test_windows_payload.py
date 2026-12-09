"""Package input boundaries and Windows browser handoff."""
import importlib.util
import io
from pathlib import Path
import tempfile
import sqlite3
import unittest
import zipfile
from windows_payload import extract, ROOT, provider_adapter

spec=importlib.util.spec_from_file_location('windows_browser',ROOT/'migration/windows/native_open.py')
browser=importlib.util.module_from_spec(spec);spec.loader.exec_module(browser)


class PackageSafety(unittest.TestCase):
    def test_archive_cannot_escape_staging(self):
        for name in ('../outside','/absolute','addon/../../outside','C:/absolute','addon\\outside'):
            data=io.BytesIO()
            safe=name.replace('\\','/')
            with zipfile.ZipFile(data,'w') as z:z.writestr(safe,b'fixture')
            raw=data.getvalue().replace(safe.encode(),name.encode())
            with self.subTest(name=name),tempfile.TemporaryDirectory() as folder:
                with self.assertRaises(ValueError):extract(raw,Path(folder))

    def test_source_symlink_is_rejected(self):
        data=io.BytesIO()
        with zipfile.ZipFile(data,'w') as z:
            entry=zipfile.ZipInfo('addon/link');entry.create_system=3;entry.external_attr=0o120777<<16
            z.writestr(entry,'../../outside')
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):extract(data.getvalue(),Path(folder))

    def test_provider_database_keeps_integrity_checks_and_closes_before_cleanup(self):
        import provider_addons
        provider_adapter(provider_addons)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'source.db'
            db=sqlite3.connect(path)
            db.execute('CREATE TABLE mappings(id INTEGER)');db.commit();db.close()
            data=path.read_bytes()
            provider_addons.validate_asset(data,{'format':'sqlite','tables':{'mappings':['id']},'bytes':len(data)})
            with self.assertRaises(ValueError):
                provider_addons.validate_asset(data,{'format':'sqlite','tables':{'other':['id']}})
        # Both success and failure paths must leave no locked temporary file.

    def test_only_web_urls_are_opened(self):
        for value in ('file:///C:/test','cmd:calc','https://example.com/\ncommand','https:///missing'):
            self.assertFalse(browser.allowed(value))
        self.assertTrue(browser.allowed('https://example.com/oauth?code=synthetic'))


if __name__=='__main__':unittest.main()
