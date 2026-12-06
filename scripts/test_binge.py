"""binge (auto-play the next episode): what is remembered at the start, what starts at a natural end, and what never does. No Kodi."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap'))
import binge  # noqa: E402

EP = {'type': 'episode', 'showtitle': 'The Bear', 'season': 2, 'episode': 3, 'uniqueid': {'tvshow.tmdb': '136315'}, 'file': 'x'}


def make(item=EP, size=0, position=0, off=False, clock=None):
    started = []

    def rpc(method, params):
        if method == 'Player.GetActivePlayers':
            return {'result': [{'playerid': 1, 'type': 'video'}]}
        if method == 'Player.GetItem':
            return {'result': {'item': item}}
        if method == 'Player.GetProperties':
            return {'result': {'playlistid': 1 if size else -1, 'position': position}}
        return {'result': {'size': size}}
    visible = lambda cond: off and cond == 'Skin.HasSetting(%s)' % binge.NO_AUTO
    now = [1000.0]
    b = binge.Binge(rpc, visible, started.append, clock=lambda: now[0])
    return b, started, now


class Binge(unittest.TestCase):
    def test_a_natural_end_asks_for_the_next_episode(self):
        b, started, _ = make()
        b.started()
        self.assertTrue(b.stopped('{"end": true}'))
        self.assertEqual(started, [EP])

    def test_a_stop_by_the_person_starts_nothing(self):
        b, started, _ = make()
        b.started()
        self.assertFalse(b.stopped('{"end": false}'))
        self.assertEqual(started, [])

    def test_a_film_starts_nothing(self):
        b, started, _ = make(item={'type': 'movie', 'title': 'Heat'})
        b.started()
        self.assertFalse(b.stopped('{"end": true}'))

    def test_the_switch_turns_it_off(self):
        b, started, _ = make(off=True)
        b.started()
        self.assertFalse(b.stopped('{"end": true}'))
        self.assertEqual(started, [])

    def test_a_playlist_with_more_items_plays_on_by_itself(self):
        b, started, _ = make(size=5, position=1)
        b.started()
        self.assertFalse(b.stopped('{"end": true}'))

    def test_the_end_of_a_playlist_still_asks(self):
        b, started, _ = make(size=5, position=4)
        b.started()
        self.assertTrue(b.stopped('{"end": true}'))

    def test_one_end_asks_once_and_a_second_stop_does_not(self):
        b, started, _ = make()
        b.started()
        b.stopped('{"end": true}')
        self.assertFalse(b.stopped('{"end": true}'))
        self.assertEqual(len(started), 1)

    def test_three_in_a_row_then_it_asks(self):
        b, started, now = make()
        paused = []
        b.pause = paused.append
        for n in range(3):
            b.started()
            now[0] += 3000
            b.stopped('{"end": true}')
        self.assertEqual((len(started), len(paused)), (2, 1))

    def test_a_start_by_the_person_begins_the_count_again(self):
        b, started, now = make()
        b.pause = lambda item: None
        for n in range(2):
            b.started()
            now[0] += 3000
            b.stopped('{"end": true}')
        b.chained = False           # the person started the next one themselves
        b.started()
        now[0] += 3000
        self.assertTrue(b.stopped('{"end": true}'))

    def test_bad_data_is_a_no(self):
        b, _, _ = make()
        b.started()
        self.assertFalse(b.stopped('not json'))

    def test_the_setting_is_a_switch_on_the_streaming_page(self):
        import settings_page
        ids = {sw['id']: sw for sw in settings_page.switches(settings_page.STREAM)}
        self.assertEqual((ids[9603]['setting'], ids[9603]['inverted']), (binge.NO_AUTO, True))


if __name__ == '__main__':
    unittest.main()
