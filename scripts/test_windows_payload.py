"""Package input boundaries and Windows browser handoff."""
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
import zipfile
from windows_payload import extract, ROOT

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

    def test_only_web_urls_are_opened(self):
        for value in ('file:///C:/test','cmd:calc','https://example.com/\ncommand','https:///missing'):
            self.assertFalse(browser.allowed(value))
        self.assertTrue(browser.allowed('https://example.com/oauth?code=synthetic'))


if __name__=='__main__':unittest.main()
