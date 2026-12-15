"""The open record says what was opened (owner, 2026-12-15): title, kind, file, source, size, codec, open number, cache layers, stage times, requests. Titles here are placeholders."""
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import open_collect
import open_facts as f
import open_timing
import open_trace
import own_pipeline


class Home(dict):
    def setProperty(self, k, v): self[k] = str(v)
    def getProperty(self, k): return self.get(k, '')
    def clearProperty(self, k): self.pop(k, None)


DRIVE_ID = '1AbCdEfGhIjKlMnOpQrStUvWxYz012345'


class Names(unittest.TestCase):
    def test_a_file_name_never_carries_an_id_a_query_or_an_address(self):
        self.assertEqual(f.file_name('http://127.0.0.1:8123/drive/%s/Title.A.2012.1080p.mkv?x=1' % DRIVE_ID), 'Title.A.2012.1080p.mkv')
        self.assertEqual(f.file_name('plugin://plugin.googledrive/?action=play&item_id=%s' % DRIVE_ID), '-')
        self.assertEqual(f.file_name('/var/mobile/Media/Show S01E02.mp4'), 'Show S01E02.mp4')
        self.assertEqual(f.file_name(''), '-')
        self.assertNotIn(DRIVE_ID, f.clean('x %s y' % DRIVE_ID))
        self.assertNotIn('|', f.clean('a|b'))
        self.assertNotIn('://', f.clean('see https://host.example/p?token=abc now'))

    def test_the_source_type_and_route_come_from_what_played(self):
        self.assertEqual(f.source_type('http://127.0.0.1:1/drive/id/n.mkv', 'library'), 'Drive')
        self.assertEqual(f.source_type('https://cdn.example/dl/x', 'own'), 'debrid stream')
        self.assertEqual(f.source_type('http://127.0.0.1:9/m', 'own'), 'debrid stream')
        self.assertEqual(f.source_type('/var/x/y.mp4', 'local copy'), 'downloaded')
        self.assertEqual(f.source_type('http://x/y.m3u8', 'live'), 'live')
        self.assertEqual(f.source_type('http://x/y', 'sports game'), 'sports')
        self.assertEqual(f.route_of('http://127.0.0.1:1/drive/id/n.mkv'), 'proxy')
        self.assertEqual(f.route_of('http://127.0.0.1:1/drive/id/prepared.mp4'), 'prepared')
        self.assertEqual(f.route_of('http://127.0.0.1:9/m', 'cache 3/3 wait 0.1 s'), 'cache')
        self.assertEqual(f.route_of('https://cdn.example/x', 'direct 1/3 wait 2.0 s'), 'direct')
        self.assertEqual(f.route_of('/var/x/y.mp4'), 'local')

    def test_the_open_number_counts_per_title(self):
        table = {}
        key = f.identity({'kind': 'episode', 'title': 'Title A', 'season': '2', 'episode': '9'})
        self.assertEqual([f.open_number(key, table) for _ in range(4)], ['first', 'second', 'third', '4th'])
        self.assertEqual(f.open_number(f.identity({'title': 'Title B'}), table), 'first')


class Facts(unittest.TestCase):
    def test_facts_are_reset_noted_and_layers_collected_once(self):
        home = Home()
        f.note(home, title='Title A', size=123, empty='', none=None)
        f.hit(home, 'resume_cache')
        f.hit(home, 'resume_cache')
        f.hit(home, 'link_cache')
        data = f.read(home)
        self.assertEqual((data['title'], data['size'], data['caches']), ('Title A', 123, 'resume_cache,link_cache'))
        self.assertNotIn('empty', data)
        f.reset(home)
        self.assertEqual(f.read(home), {})

    def test_a_bad_property_reads_as_empty(self):
        home = Home()
        home[f.PROP] = 'not json'
        self.assertEqual(f.read(home), {})


class Build(unittest.TestCase):
    def fields(self, **over):
        facts = {'title': 'Title A', 'kind': 'episode', 'season': '2', 'episode': '9', 'file': 'Title.A.S02E09.2160p.mkv', 'size': 2621445839, 'caches': 'resume_cache,link_cache', 'first_block': 2.3}
        facts.update(over)
        probe = {'playing': 'http://127.0.0.1:9/m', 'net': 'wifi', 'vcodec': 'hevc', 'res': '2160', 'duration': 1425.0, 'reqs': 14, 'bytes': 31457280}
        stages = {'found': 2.1, 'ranked': 2.4, 'picked': 5.0, 'link': 6.2, 'handover': 7.9}
        return f.build(facts, probe, stages, 'own', 9.6, 14.3, 'second')

    def test_the_record_has_every_field_the_owner_asked_for(self):
        out = self.fields()
        for key in ('open', 'via', 'type', 'route', 'net', 'title', 'kind', 'season', 'episode', 'file', 'size', 'container', 'vcodec', 'res', 'kbps', 'dur', 'caches',
                    't_find', 't_rank', 't_pick', 't_resolve', 't_handover', 't_first_block', 't_ready', 'kodi_s', 't_picture', 'reqs', 'bytes'):
            self.assertIn(key, out, key)
        self.assertEqual((out['open'], out['type'], out['route'], out['container'], out['kbps'], out['kodi_s']), ('second', 'debrid stream', 'cache', 'mkv', 14716, '1.7'))
        self.assertEqual((out['t_find'], out['t_rank'], out['t_pick'], out['t_resolve'], out['t_handover'], out['t_ready'], out['t_picture']), ('2.1', '2.4', '5.0', '6.2', '7.9', '9.6', '14.3'))
        self.assertEqual(list(out)[:3], ['open', 'via', 'type'])      # the order is stable: a table can be read straight from the log

    def test_what_is_not_known_reads_a_dash_or_is_left_out(self):
        out = f.build({}, {'playing': '/var/x/y.mp4'}, {}, 'library', None, 4.7, 'first')
        self.assertEqual((out['size'], out['kbps'], out['dur'], out['vcodec'], out['frag_index'], out['caches'], out['title']), ('-', '-', '-', '-', '-', 'none', '-'))
        self.assertNotIn('t_find', out)
        self.assertNotIn('reqs', out)

    def test_the_text_has_no_bar_inside_a_value_and_no_id(self):
        out = self.fields(title='Title|A', file='x %s y' % DRIVE_ID)
        line = f.text(out)
        self.assertTrue(line.startswith(' | open=second | via=own'))
        self.assertNotIn(DRIVE_ID, line)
        self.assertEqual(line.count(' | '), len(out))


class Stages(unittest.TestCase):
    def test_the_trace_marks_become_seconds_since_the_tap_and_are_kept_for_the_record(self):
        home = Home()
        text = 'tap@100.000,found@102.100,ranked@102.400,picked@105.000,link@106.200,handover@107.900'
        self.assertEqual(open_trace.stages(text, 110.0), {'found': 2.1, 'ranked': 2.4, 'picked': 5.0, 'link': 6.2, 'handover': 7.9})
        self.assertEqual(open_trace.stages(text, 9999.0), {})       # a stale trace claims nothing
        home.setProperty(open_trace.PROP, text)
        lines = []
        open_trace.finish(home, {'route': 'cache'}, lines.append, clock=lambda: 110.0)
        data = f.read(home)
        self.assertEqual((data['s_found'], data['s_link'], data['s_handover']), (2.1, 6.2, 7.9))
        self.assertIn('to first frame', lines[0])

    def test_a_new_open_forgets_the_last_ones_facts(self):
        home = Home()
        f.note(home, title='Title A')
        open_trace.begin(home)
        self.assertEqual(f.read(home), {})

    def test_the_pipelines_own_lines_mark_the_stages(self):
        marks = []
        own_pipeline.TRACE[0] = marks.append
        try:
            for text in ('find total=12 outcome=ok took=2.0s', 'rank top=cached 1080p 2.0GB', 'quality wanted=1080p rows=3', 'play result=PLAY took=4.0s'):
                own_pipeline.line(lambda t: None, text)
        finally:
            own_pipeline.TRACE[0] = None
        self.assertEqual(marks, ['found', 'ranked', 'picked'])
        own_pipeline.line(lambda t: None, 'find total=1')      # no hook: nothing happens, nothing raises


class Record(unittest.TestCase):
    def test_the_record_line_keeps_its_old_fields_and_appends_the_new_ones(self):
        open_timing.DETAIL[1.0] = (9.6, 'resolve 6.2 s')
        home = Home()
        old = open_timing.record(1.0, 'own', 14.3, 4.7, home)
        open_timing.DETAIL[1.0] = (9.6, 'resolve 6.2 s')
        new = open_timing.record(1.0, 'own', 14.3, 4.7, home, {'open': 'second', 'title': 'Title A'})
        self.assertTrue(new.startswith(old))
        self.assertTrue(new.endswith(' | open=second | title=Title A'))

    def test_the_first_picture_writes_the_line_and_one_json_diagnostic(self):
        lines = []
        open_timing.WAITING.clear()
        open_timing.WAITING[10.0] = (19.6, 'own')
        open_timing.DETAIL[10.0] = (9.6, '')
        open_timing.check_moving(lines.append, lambda: True, now=24.3, home=Home(), facts=lambda via, ready, picture: {'open': 'first', 'title': 'Title A', 't_picture': '%.1f' % picture})
        record = [l for l in lines if l.startswith('Kodi iOS open record:')]
        diag = [l for l in lines if l.startswith('Kodi iOS diagnostic ')]
        self.assertEqual((len(record), len(diag)), (1, 1))
        self.assertIn('t_picture=14.3', record[0])
        payload = json.loads(diag[0][len('Kodi iOS diagnostic '):])
        self.assertEqual((payload['component'], payload['event'], payload['title'], payload['open']), ('open', 'record', 'Title A', 'first'))

    def test_a_failing_collector_leaves_the_old_line(self):
        lines = []
        open_timing.WAITING.clear()
        open_timing.WAITING[10.0] = (19.6, 'own')
        open_timing.DETAIL[10.0] = (9.6, '')
        def boom(via, ready, picture):
            raise RuntimeError('x')
        open_timing.check_moving(lines.append, lambda: True, now=24.3, home=Home(), facts=boom)
        record = [l for l in lines if l.startswith('Kodi iOS open record:')]
        self.assertEqual(len(record), 1)
        self.assertNotIn(' | open=', record[0])


class Collect(unittest.TestCase):
    def xbmc(self, playing, **labels):
        player = types.SimpleNamespace(getPlayingFile=lambda: playing, getTotalTime=lambda: 1425.0)
        return types.SimpleNamespace(Player=lambda: player, getInfoLabel=lambda label: labels.get(label, ''))

    def test_a_downloaded_file_gets_its_size_from_the_disk(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'Show S01E01.mp4')
            Path(path).write_bytes(b'x' * 4096)
            vfs = types.SimpleNamespace(translatePath=lambda p: p)
            home = Home()
            f.note(home, title='Show', kind='episode', season='1', episode='1')
            with mock.patch.dict(sys.modules, {'cache_tune': types.SimpleNamespace(link_kind=lambda: 'wifi')}):
                out = open_collect.fields(home, self.xbmc(path, **{'VideoPlayer.VideoCodec': 'h264', 'VideoPlayer.VideoResolution': '1080'}), vfs, 'library', 0.5, 1.3)
        self.assertEqual((out['type'], out['route'], out['size'], out['vcodec'], out['res'], out['net'], out['file'], out['container']),
                         ('downloaded', 'local', 4096, 'h264', '1080', 'wifi', 'Show S01E01.mp4', 'mp4'))

    def test_the_cache_route_reads_size_and_counts_from_the_cache(self):
        home = Home()
        remote = types.SimpleNamespace(stats=lambda window: {'size': 2621445839, 'http_requests': 14, 'read_bytes': 31457280})
        with mock.patch.dict(sys.modules, {'remote_media': remote, 'cache_tune': types.SimpleNamespace(link_kind=lambda: 'cellular')}):
            out = open_collect.fields(home, self.xbmc('http://127.0.0.1:9/m'), None, 'own', 9.6, 14.3)
        self.assertEqual((out['size'], out['reqs'], out['bytes'], out['net'], out['route']), (2621445839, 14, 31457280, 'cellular', 'cache'))

    def test_the_open_number_rises_with_each_open_of_the_same_title(self):
        f.OPENS.clear()
        home = Home()
        for expected in ('first', 'second'):
            f.note(home, title='Title Z', kind='movie')
            with mock.patch.dict(sys.modules, {'cache_tune': types.SimpleNamespace(link_kind=lambda: 'wifi')}):
                out = open_collect.fields(home, self.xbmc('/var/x/z.mkv'), None, 'library', 1.0, 2.0)
            self.assertEqual(out['open'], expected)

    def test_a_broken_player_gives_a_record_with_dashes_not_an_exception(self):
        broken = types.SimpleNamespace(Player=lambda: (_ for _ in ()).throw(RuntimeError('x')), getInfoLabel=lambda label: (_ for _ in ()).throw(RuntimeError('x')))
        out = open_collect.fields(Home(), broken, None, 'library', 1.0, 2.0)
        self.assertEqual(out['size'], '-')


if __name__ == '__main__':
    unittest.main()
