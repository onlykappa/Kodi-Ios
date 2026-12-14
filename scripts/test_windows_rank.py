import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
import own_pipeline as p  # noqa: E402


def row(quality, gb, cache=None, name=None):
    return {'quality': quality, 'size': gb * 1073741824, 'size_gb': gb, 'cache': cache or p.CACHED, 'name': name or 'Show.S01E01.%s' % quality, 'seeders': 10}


class WindowsRecommendsTheBest1080p(unittest.TestCase):
    """Owner 2026-12-14: on Windows the recommended pick (Best match, the sheet's BEST FIT) is the best 1080p when one exists; 4K stays listed."""

    def order(self, rows, os_name):
        with mock.patch.object(p, '_os_name', types.SimpleNamespace(name=os_name)), mock.patch.object(p, 'size_gb', lambda i: i['size_gb']):
            return [i['quality'] for i in p.rank(rows, episode=True)]

    def test_windows_puts_1080p_before_4k(self):
        self.assertEqual(self.order([row('4k', 8), row('1080p', 2), row('720p', 1)], 'nt'), ['1080p', '4k', '720p'])

    def test_other_systems_keep_4k_first(self):
        self.assertEqual(self.order([row('4k', 8), row('1080p', 2), row('720p', 1)], 'posix'), ['4k', '1080p', '720p'])

    def test_a_4k_still_leads_when_there_is_no_1080p(self):
        self.assertEqual(self.order([row('720p', 1), row('4k', 8)], 'nt'), ['4k', '720p'])

    def test_a_stored_4k_still_beats_a_1080p_the_service_must_fetch(self):
        self.assertEqual(self.order([row('1080p', 2, p.UNCACHED), row('4k', 8, p.CACHED)], 'nt'), ['4k', '1080p'])

    def test_1440p_counts_with_1080p(self):
        self.assertEqual(self.order([row('4k', 8), row('1440p', 4)], 'nt'), ['1440p', '4k'])


if __name__ == '__main__':
    unittest.main()
