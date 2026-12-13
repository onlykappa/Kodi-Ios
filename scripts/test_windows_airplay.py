import os
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True   # never leave __pycache__ in the add-on folder (test_windows_package.py checks it)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/windows/service.kodi.windows.bootstrap'))
import airplay_spike as spike  # noqa: E402
import airplay_client  # noqa: E402
import playontv_ui as pt  # noqa: E402
import airplay_tvos26 as tv26  # noqa: E402
import airplay_relay as relay  # noqa: E402
import plistlib  # noqa: E402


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


STUB = """
import asyncio
class _Conf:
    def __init__(self, ident, name): self.identifier, self.name, self.device_info, self.creds = ident, name, None, None
    def set_credentials(self, protocol, value): self.creds = value
class _Atv:
    class stream:
        @staticmethod
        async def play_url(url): pass
    class remote_control:
        @staticmethod
        async def stop(): pass
    def close(self): pass
class _Pairing:
    has_paired = False
    class service: credentials = 'key-1'
    async def begin(self): pass
    def pin(self, n): self.has_paired = n == 1234
    async def finish(self): pass
    async def close(self): pass
async def scan(loop, timeout=5, protocol=None): return [_Conf('id-1', 'Living room')]
async def connect(conf, loop):
    if conf.creds is None: raise RuntimeError('AuthenticationError: no credentials')
    return _Atv()
async def pair(conf, protocol, loop): return _Pairing()
__version__ = 'stub'
"""
CONST = "class Protocol:\n    AirPlay = 'airplay'\n"


class Helper(unittest.TestCase):
    """The helper and its client talk in JSON lines; pyatv is a stub here (the real one is a Windows-only package)."""
    def setUp(self):
        import stat
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        (root / 'lib_airplay' / 'python311').mkdir(parents=True)
        launcher = root / 'lib_airplay' / 'python311' / 'python.exe'
        launcher.write_text('#!/bin/sh\nexec %s "$@"\n' % sys.executable)
        launcher.chmod(launcher.stat().st_mode | stat.S_IEXEC)
        stub = root / 'lib_airplay' / 'py311' / 'pyatv'
        stub.mkdir(parents=True)
        (stub / '__init__.py').write_text(STUB)
        (stub / 'const.py').write_text(CONST)
        import shutil
        shutil.copy(str(Path(spike.__file__).with_name('airplay_helper.py')), str(root / 'airplay_helper.py'))
        self.root = str(root)
        self.old = os.environ.get('PYTHONPATH')
        os.environ['PYTHONPATH'] = str(root / 'lib_airplay' / 'py311')
        self.addCleanup(lambda: os.environ.pop('PYTHONPATH') if self.old is None else os.environ.__setitem__('PYTHONPATH', self.old))

    def test_scan_pair_and_play(self):
        h = airplay_client.Helper(self.root)
        self.assertTrue(h.start(wait=20), h.ready)
        self.assertEqual(h.ready['pyatv'], 'stub')
        scan = h.call({'cmd': 'scan', 'timeout': 1})
        self.assertEqual([d['name'] for d in scan['devices']], ['Living room'])
        device = scan['devices'][0]['id']
        first = h.call({'cmd': 'play', 'id': device, 'url': 'http://x/y.m3u8', 'credentials': None, 'seconds': 0})
        self.assertFalse(first['ok'])
        self.assertIn('Authentication', first['text'])
        self.assertTrue(h.call({'cmd': 'pair_begin', 'id': device})['ok'])
        wrong = h.call({'cmd': 'pair_pin', 'pin': 1})
        self.assertFalse(wrong['paired'])
        self.assertTrue(h.call({'cmd': 'pair_begin', 'id': device})['ok'])
        right = h.call({'cmd': 'pair_pin', 'pin': 1234})
        self.assertEqual((right['paired'], right['credentials']), (True, 'key-1'))
        played = h.call({'cmd': 'play', 'id': device, 'url': 'http://x/y.m3u8', 'credentials': 'key-1', 'seconds': 0})
        self.assertTrue(played['ok'], played)
        h.stop()
        self.assertEqual(h.call({'cmd': 'scan'})['error'], 'NotRunning')

    def test_a_library_that_does_not_load_says_why(self):
        os.environ['PYTHONPATH'] = self.root          # no pyatv on the path
        h = airplay_client.Helper(self.root)
        self.assertFalse(h.start(wait=20))
        self.assertEqual(h.ready['error'], 'ModuleNotFoundError')
        h.stop()

    def test_no_python_in_the_package(self):
        with tempfile.TemporaryDirectory() as empty:
            h = airplay_client.Helper(empty)
            self.assertFalse(h.start())
            self.assertEqual(h.ready['error'], 'NoHelper')


class PlayOnTVFlow(unittest.TestCase):
    def test_clock_and_percent(self):
        self.assertEqual(pt.clock(2292), '38:12')
        self.assertEqual(pt.clock(3773), '1:02:53')
        self.assertEqual(pt.clock(None), '')
        self.assertEqual(pt.percent(30, 120), 25.0)
        self.assertEqual(pt.percent(5, 0), 0.0)
        self.assertEqual(pt.percent(500, 100), 100.0)

    def test_choose_list_says_ready_only_for_a_saved_key(self):
        props = pt.device_props([{'id': 'a', 'name': 'Bedroom'}, {'id': 'b', 'name': 'Living Room'}], {'a': 'key'})
        self.assertEqual((props['pt.s1'], props['pt.s2'], props['pt.n3']), ('ready', 'pin', ''))

    def test_pin_takes_four_digits_and_backspace(self):
        digits = ''
        for k in (1, 2, 3, 4, 5):
            digits = pt.pin_step(digits, ('digit', k))
        self.assertEqual(digits, '1234')
        self.assertEqual(pt.pin_step(digits, ('back', None)), '123')
        self.assertEqual(pt.pin_step('', ('back', None)), '')

    def test_what_can_be_sent_of_the_playing_file(self):
        self.assertEqual(pt.classify('http://127.0.0.1:8123/x.mp4'), ('none', ''))
        self.assertEqual(pt.classify('plugin://plugin.video.x/?a=1'), ('none', ''))
        self.assertEqual(pt.classify('https://example.com/a.mp4'), ('url', 'https://example.com/a.mp4'))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'a.mp4')
            open(path, 'wb').close()
            self.assertEqual(pt.classify(path), ('file', path))
        self.assertEqual(pt.classify(''), ('none', ''))

    def test_which_failures_ask_for_a_pin(self):
        self.assertTrue(pt.needs_pin({'ok': False, 'error': 'AuthenticationError'}))
        self.assertTrue(pt.needs_pin({'ok': False, 'error': 'X', 'text': 'device needs pairing'}))
        self.assertFalse(pt.needs_pin({'ok': False, 'error': 'Timeout'}))
        self.assertFalse(pt.needs_pin({'ok': True}))


class TvOS26(unittest.TestCase):
    def test_command_body_nests_the_command_as_a_plist(self):
        outer = plistlib.loads(tv26.command_body({'type': 'setRate', 'rate': 1.0}))
        self.assertEqual(plistlib.loads(outer['params']['data']), {'type': 'setRate', 'rate': 1.0})

    def test_play_commands_queue_then_set_properties_then_rate(self):
        commands = tv26.play_commands('http://tv/video.mp4', 0, 'ID')
        self.assertEqual([c['type'] for c in commands], ['insertPlayQueueItem', 'setProperty', 'setProperty', 'setRate'])
        self.assertEqual(commands[0]['item'], {'uuid': 'ID', 'mediaType': 'file', 'Content-Location': 'http://tv/video.mp4'})
        self.assertEqual(tv26.play_commands('u', 12, 'ID')[0]['item']['Start-Position-Seconds'], 12)

    def test_event_state(self):
        self.assertEqual(tv26.event_state({'type': 'playbackState', 'params': {'playbackState': 'playing'}}), 'playing')
        self.assertEqual(tv26.event_state({'type': 'playbackState', 'name': 'stopped'}), 'stopped')
        self.assertIsNone(tv26.event_state({'type': 'other'}))
        self.assertIsNone(tv26.event_state(None))


    def test_helper_puts_its_own_folder_on_sys_path_before_the_import(self):
        import subprocess
        folder = Path(__file__).resolve().parents[1] / 'migration' / 'windows' / 'service.kodi.windows.bootstrap'
        code = ("import runpy,sys; m = runpy.run_path(%r, run_name='helper_test'); "
                "sys.path[:] = [p for p in sys.path if p != %r]; m['own_folder_on_path'](); import airplay_tvos26; print('ok')" % (str(folder / 'airplay_helper.py'), str(folder)))
        done = subprocess.run([sys.executable, '-B', '-I', '-c', code], cwd=tempfile.gettempdir(), capture_output=True, text=True)
        self.assertEqual(done.stdout.strip(), 'ok', done.stderr)
        text = (folder / 'airplay_helper.py').read_text(encoding='utf-8')
        self.assertLess(text.index('own_folder_on_path()\n        import airplay_tvos26'), text.index('airplay_tvos26.apply'))

    def test_start_decision(self):
        d = tv26.start_decision
        self.assertEqual(d(None, None, 0.2), 'wait')
        self.assertEqual(d('loading', None, 0.3), 'playing')
        self.assertEqual(d('playing', None, 0.3), 'playing')
        self.assertEqual(d('stopped', None, 0.3), 'failed')
        self.assertEqual(d(None, 'setRate 500', 0.3), 'failed')
        self.assertEqual(d('loading', 'setRate 500', 0.3), 'failed')
        self.assertEqual(d(None, None, 15.0), 'fallback')
        self.assertEqual(d(None, None, 9, fallback=8), 'fallback')

    def test_the_wait_for_the_tv_is_long_and_the_answer_is_not(self):
        self.assertGreaterEqual(tv26.WAIT_SECONDS, 240)
        self.assertLessEqual(tv26.FALLBACK_SECONDS, 15)
        self.assertEqual(tv26.reset.__name__, 'reset')

    def test_event_progress_and_progress(self):
        self.assertEqual(tv26.event_progress({'type': 'timeJumped', 'position': 12.5, 'duration': 600}), (12.5, 600.0))
        self.assertEqual(tv26.event_progress({'params': {'currentTime': 3, 'totalTime': 90}}), (3.0, 90.0))
        self.assertEqual(tv26.event_progress({'position': True}), (None, None))
        self.assertEqual(tv26.event_progress(None), (None, None))
        self.assertEqual(tv26.progress({'position': 10.0, 'duration': 100.0, 'at': 50.0, 'state': 'playing'}, 55.0), (15.0, 100.0))
        self.assertEqual(tv26.progress({'position': 10.0, 'duration': 100.0, 'at': 50.0, 'state': 'paused'}, 55.0), (10.0, 100.0))
        self.assertEqual(tv26.progress({'position': 99.0, 'duration': 100.0, 'at': 0.0, 'state': 'playing'}, 50.0), (100.0, 100.0))
        self.assertEqual(tv26.progress({'position': None, 'duration': None}, 1.0), (None, None))

    def test_now_page_hides_the_bar_when_the_position_is_unknown(self):
        unknown = pt.now_props(None, None, 'loading', 'Facts')
        self.assertEqual((unknown['pt.bar'], unknown['pt.at'], unknown['pt.left'], unknown['pt.facts']), ('0', '', '', pt.PREPARING))
        known = pt.now_props(65, 3600, 'playing', 'Facts')
        self.assertEqual((known['pt.bar'], known['pt.at'], known['pt.left'], known['pt.facts']), ('1', '1:05', '-58:55', 'Facts'))
        self.assertEqual(pt.now_props(None, None, 'playing', 'Facts')['pt.facts'], 'Facts')


class RelayTests(unittest.TestCase):
    DATA = bytes(range(256)) * 40000   # 10.24 MB, so the 4 MB blocks are 3

    def setUp(self):
        import http.server
        import threading
        data = self.DATA
        seen = self.seen = []

        class Upstream(http.server.BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *a):
                pass

            def do_GET(self):
                span = relay.parse_range(self.headers.get('Range'), len(data))
                seen.append(self.headers.get('Range'))
                start, end = span if isinstance(span, tuple) else (0, len(data) - 1)
                body = data[start:end + 1]
                self.send_response(206)
                self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, len(data)))
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Content-Type', 'video/mp4')
                self.end_headers()
                self.wfile.write(body)
        self.upstream = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Upstream)
        threading.Thread(target=self.upstream.serve_forever, daemon=True).start()
        logged = self.logged = []
        self.relay = relay.Relay('http://127.0.0.1:%d/drive/abc123secret' % self.upstream.server_address[1], log=logged.append, address='127.0.0.1')
        self.url = self.relay.start()

    def tearDown(self):
        self.relay.stop()
        self.upstream.shutdown()
        self.upstream.server_close()

    def get(self, url, headers=None, method='GET'):
        request = urllib.request.Request(url, headers=headers or {}, method=method)
        return urllib.request.urlopen(request, timeout=10)

    def test_range_returns_206_and_the_right_bytes(self):
        reply = self.get(self.url, {'Range': 'bytes=5000000-5000099'})
        self.assertEqual(reply.status, 206)
        self.assertEqual(reply.read(), self.DATA[5000000:5000100])
        self.assertEqual(reply.headers['Content-Range'], 'bytes 5000000-5000099/%d' % len(self.DATA))

    def test_full_get_and_head(self):
        self.assertEqual(self.get(self.url).read(), self.DATA)
        head = self.get(self.url, method='HEAD')
        self.assertEqual((head.status, head.headers['Content-Length'], head.headers['Accept-Ranges']), (200, str(len(self.DATA)), 'bytes'))
        self.assertEqual(head.read(), b'')

    def test_open_ended_and_suffix_ranges(self):
        self.assertEqual(self.get(self.url, {'Range': 'bytes=-100'}).read(), self.DATA[-100:])
        self.assertEqual(self.get(self.url, {'Range': 'bytes=10239000-'}).read(), self.DATA[10239000:])

    def test_bad_token_is_refused_and_unsatisfiable_range(self):
        import urllib.error
        base = self.url.rsplit('/', 2)[0]
        for path in ('/video.mp4', '/wrong/video.mp4', '/'):
            with self.assertRaises(urllib.error.HTTPError) as caught:
                self.get(base + path)
            self.assertEqual(caught.exception.code, 404)
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.get(self.url, {'Range': 'bytes=99999999-'})
        self.assertEqual(caught.exception.code, 416)

    def test_small_ranges_are_answered_from_the_cache(self):
        import time
        time.sleep(0.5)   # the head and the tail are filled when the relay starts
        before = len(self.seen)
        for start in (0, 1000, 10239000, 5):
            self.get(self.url, {'Range': 'bytes=%d-%d' % (start, start + 50)}).read()
        self.assertEqual(len(self.seen), before)

    def test_reset_by_the_tv_does_not_break_the_relay(self):
        import socket
        host, port = self.url.split('/')[2].split(':')
        path = '/' + self.url.split('/', 3)[3]
        sock = socket.create_connection((host, int(port)))
        sock.sendall(('GET %s HTTP/1.1\r\nHost: x\r\n\r\n' % path).encode())
        sock.recv(10)
        sock.close()   # abandoned in the middle of the body
        self.assertEqual(self.get(self.url, {'Range': 'bytes=0-9'}).read(), self.DATA[:10])

    def test_nothing_private_is_logged_and_one_token_per_play(self):
        text = ' '.join(self.logged)
        self.assertNotIn(self.relay.token, text)
        self.assertNotIn('abc123secret', text)
        self.assertNotIn('127.0.0.1', text)
        other = relay.Relay('http://127.0.0.1:1/drive/x', address='127.0.0.1')
        self.assertNotEqual(other.token, self.relay.token)
        self.assertGreaterEqual(len(self.relay.token), 20)

    def test_stop_closes_the_port(self):
        host, port = self.url.split('/')[2].split(':')
        self.relay.stop()
        import socket
        with self.assertRaises(OSError):
            socket.create_connection((host, int(port)), timeout=2)

    def test_a_block_is_read_from_the_source_once_when_two_requests_ask(self):
        import threading
        import time
        calls = []

        def slow(a, b):
            calls.append(a)
            time.sleep(0.3)
            return b'y' * (b - a + 1)
        cache = relay.BlockCache(slow, 100 * 1024 * 1024)
        threads = [threading.Thread(target=cache.block_bytes, args=(40,)) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(calls), 1)

    def test_after_a_failed_read_one_waiter_retries_and_the_rest_share_it(self):
        import threading
        import time
        calls = []

        def flaky(a, b):
            calls.append(a)
            time.sleep(0.3)
            if len(calls) == 1:
                raise OSError('drive hiccup')
            return b'z' * (b - a + 1)
        cache = relay.BlockCache(flaky, 100 * 1024 * 1024)
        results = []

        def ask():
            try:
                results.append(len(cache.block_bytes(40)))
            except OSError:
                results.append('error')
        threads = [threading.Thread(target=ask) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(calls), 2)
        self.assertEqual(results.count('error'), 1)
        self.assertEqual(cache.flying, {})

    def test_read_ahead_skips_a_block_already_in_flight(self):
        import threading
        cache = relay.BlockCache(lambda a, b: b'x' * (b - a + 1), 100 * 1024 * 1024)
        cache.flying[41] = threading.Event()
        started = []
        cache._quiet = lambda n: started.append(n)
        list(cache.read(40 * cache.block, 40 * cache.block + 10))
        self.assertEqual(started, [])
        self.assertFalse(cache._idle(40))
        self.assertFalse(cache._idle(41))
        self.assertTrue(cache._idle(42))

    def test_block_cache_is_bounded(self):
        cache = relay.BlockCache(lambda a, b: b'x' * (b - a + 1), 100 * 1024 * 1024)
        for number in range(30, 60):
            cache.block_bytes(number)
        self.assertLessEqual(len(cache.recent), relay.LOOSE_BLOCKS)

    def test_classify(self):
        self.assertEqual(pt.classify('http://127.0.0.1:51500/drive/abc')[0], 'relay')
        self.assertEqual(pt.classify('http://localhost:51500/other')[0], 'none')
        self.assertEqual(pt.classify('https://example.com/a.mp4'), ('url', 'https://example.com/a.mp4'))
        self.assertEqual(pt.classify('plugin://x')[0], 'none')
        self.assertTrue(relay.is_drive_url('http://[::1]:51500/drive/x'))
        self.assertFalse(relay.is_drive_url('http://192.168.1.5:51500/drive/x'))

    def test_one_close_control_on_the_cards(self):
        for kind in ('unsupported', 'weblink', 'nohelper'):
            self.assertEqual(pt.ERRORS[kind][3], '')
        self.assertIn('web link cannot be sent', pt.ERRORS['weblink'][0])

    def test_unhandled_url_is_remembered_and_reset(self):
        tv26.ACTIVE['unhandled_url'] = True
        tv26.reset()
        self.assertFalse(tv26.ACTIVE['unhandled_url'])


if __name__ == '__main__':
    unittest.main()
