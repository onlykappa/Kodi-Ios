import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'migration/windows/service.kodi.windows.bootstrap'))
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import startup_loader as sl  # noqa: E402
import portrait  # noqa: E402


class GenreSeed(unittest.TestCase):
    def test_shipped_lists_give_distinct_pictures_for_the_genres_they_cover(self):
        seeds = json.loads((ROOT / 'migration/import-overlays/plugin.video.kodi.ios.watch/resources/seeds/listings.json').read_text(encoding='utf-8'))
        found = sl.seed_genre_photos(portrait, seeds)
        self.assertGreaterEqual(len(found), 6)
        self.assertEqual(len(set(found.values())), len(found))          # never the same picture on two tiles
        self.assertTrue(all(url.startswith(('image://', 'http')) for url in found.values()))

    def test_no_seeds_no_pictures(self):
        self.assertEqual(sl.seed_genre_photos(portrait, None), {})
        self.assertEqual(sl.seed_genre_photos(portrait, {'lists': {}}), {})

    def test_the_live_lookup_still_runs_and_does_not_replace_a_saved_picture(self):
        shown = {}
        saved = json.dumps({'time': 0, 'photos': {'35': 'http://saved/35.jpg'}})
        seeds = {'lists': {portrait.genre_photo_path(35): [{'art': {'fanart': 'http://seed/35.jpg'}}], portrait.genre_photo_path(18): [{'art': {'fanart': 'http://seed/18.jpg'}}]}}
        sl.fast_genre_photos(portrait, lambda m, p: {'files': []}, lambda k, v: shown.__setitem__(k, v), lambda: saved, lambda t: None, lambda: 1e12, seeds=seeds)
        self.assertEqual(shown[portrait.GENRE_PHOTO + '35'], 'http://saved/35.jpg')
        self.assertEqual(shown[portrait.GENRE_PHOTO + '18'], 'http://seed/18.jpg')


if __name__ == '__main__':
    unittest.main()
