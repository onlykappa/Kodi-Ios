import os
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/windows/service.kodi.windows.bootstrap'))
import airplay_spike as spike  # noqa: E402


class Range(unittest.TestCase):
    def test_header_forms(self):
        self.assertEqual(spike.parse_range('bytes=0-99', 1000), (0, 99))
        self.assertEqual(spike.parse_range('bytes=500-', 1000), (500, 999))
        self.assertEqual(spike.parse_range('bytes=-100', 1000), (900, 999))
        self.assertEqual(spike.parse_range('bytes=0-5000', 1000), (0, 999))
        self.assertIsNone(spike.parse_range('bytes=2000-', 1000))
        self.assertIsNone(spike.parse_range(None, 1000))
        self.assertIsNone(spike.parse_range('items=1-2', 1000))


class Serve(unittest.TestCase):
    def test_file_with_and_without_a_range(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'clip.mp4')
            data = bytes(range(256)) * 40
            Path(path).write_bytes(data)
            server, url = spike.serve_file(path)
            try:
                local = url.replace(url.split('/')[2].split(':')[0], '127.0.0.1')
                whole = urllib.request.urlopen(local).read()
                self.assertEqual(whole, data)
                request = urllib.request.Request(local, headers={'Range': 'bytes=10-19'})
                with urllib.request.urlopen(request) as answer:
                    self.assertEqual(answer.status, 206)
                    self.assertEqual(answer.read(), data[10:20])
                    self.assertEqual(answer.headers['Content-Range'], 'bytes 10-19/%d' % len(data))
            finally:
                server.shutdown()


if __name__ == '__main__':
    unittest.main()
