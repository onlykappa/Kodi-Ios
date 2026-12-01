"""A hand download of one episode tells the cloud route what it is for, so the copy goes under TV Shows (ISSUE-557). No Kodi."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import download_for as df  # noqa: E402


class Window:
    def __init__(self):
        self.p = {}

    def setProperty(self, k, v):
        self.p[k] = v

    def getProperty(self, k):
        return self.p.get(k, '')

    def clearProperty(self, k):
        self.p.pop(k, None)


class DownloadFor(unittest.TestCase):
    def test_an_episode_torrent_without_sxxexx_is_known_by_the_request(self):
        w = Window()
        df.say(w, 'Naruto', 46260, 1, 1, now=1000)
        got = df.asked(w, '[Erai-raws] Naruto - 001 [480p][Multiple Subtitle].mkv', now=1100)
        self.assertEqual((got['tmdb'], got['season'], got['episode'], got['title']), ('46260', '1', '1', 'Naruto'))

    def test_another_title_is_not_taken(self):
        w = Window()
        df.say(w, 'Naruto', 46260, 1, 1, now=1000)
        self.assertEqual(df.asked(w, 'Some.Other.Movie.2024.1080p.mkv', now=1010), {})

    def test_it_expires_and_a_movie_request_clears_it(self):
        w = Window()
        df.say(w, 'Naruto', 46260, 1, 1, now=1000)
        self.assertEqual(df.asked(w, 'Naruto - 001', now=1000 + df.LIFETIME + 1), {})
        df.say(w, 'Naruto', 46260, 1, 1, now=1000)
        df.clear(w)
        self.assertEqual(df.asked(w, 'Naruto - 001', now=1001), {})

    def test_the_route_and_the_download_page_use_it(self):
        lib = (ROOT / 'migration/bundled-bootstrap/resources/lib/elementum_cloud.py').read_text()
        page = (ROOT / 'migration/bundled-bootstrap/download.py').read_text()
        self.assertIn('download_for.asked', lib)
        self.assertIn('download_for.say', page)


if __name__ == '__main__':
    unittest.main()
