"""Play on TV that starts in seconds: the movie is remuxed into HLS segments while the TV watches (owner, 2026-12-15: "25 minutes, how can we shorten it").

The whole-file route reads all of a source (5.2 GB at 4 to 5 MB/s is 17 to 25 minutes) before the TV can start. A movie plays at 0.8 MB/s, so a link that gives 4 MB/s is five times
faster than the TV needs: ffmpeg copies the picture into fragmented-MP4 HLS segments as it reads, the TV is handed the playlist once three segments exist, and the rest is made while it plays.
The playlist is an EVENT playlist (it only grows, ENDLIST comes when ffmpeg is done), so the TV can seek only inside what is made. Subtitle tracks are not carried (the phone's route has the same limit
until its text-track support is ported). Off unless the file `cast_live_remux.on` is in the add-on's profile folder: an earlier try with HLS segments on this owner's Apple TV fetched the playlist
and the init segment over and over and never asked for a media segment (2026-12-14), so the first run on a TV is a test. Never logs an address or a name.
Compatible with Kodi's embedded Python 3.8."""
import os
import shutil
import subprocess
import threading
import time

import airplay_convert

FLAG = 'cast_live_remux.on'
SEGMENT = 6              # seconds per segment
CUSHION = 3              # segments made before the TV is told
WAIT = 90                # seconds ffmpeg has to make the cushion (a slow link)
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
TYPES = {'.m3u8': 'application/vnd.apple.mpegurl', '.m4s': 'video/iso.segment', '.mp4': 'video/mp4', '.ts': 'video/mp2t'}


def enabled(profile):
    """True when the person's test switch is on: the file `cast_live_remux.on` in the profile folder."""
    try:
        return os.path.isfile(os.path.join(profile, FLAG))
    except (OSError, TypeError):
        return False


def command(ffmpeg, source, args, folder):
    """The ffmpeg command line: the source, the picture/sound options of airplay_convert.plan, and the HLS output into `folder`."""
    return [ffmpeg, '-y', '-hide_banner', '-loglevel', 'error', '-i', source] + args + [
        '-sn', '-dn', '-f', 'hls', '-hls_time', str(SEGMENT), '-hls_playlist_type', 'event', '-hls_segment_type', 'fmp4',
        '-hls_fmp4_init_filename', 'init.mp4', '-hls_flags', 'independent_segments', '-hls_segment_filename', 'seg%05d.m4s', 'index.m3u8']      # relative: ffmpeg puts the init file beside where it runs, so it runs in `folder`


def segments_in(playlist_text):
    """(how many media segments the playlist lists, whether it has ended)."""
    text = str(playlist_text or '')
    return sum(1 for line in text.splitlines() if line.strip() and not line.startswith('#')), '#EXT-X-ENDLIST' in text


def read_playlist(folder):
    try:
        with open(os.path.join(folder, 'index.m3u8'), encoding='utf-8') as handle:
            return handle.read()
    except OSError:
        return ''


def serve_folder(folder, log=lambda text: None):
    """Serve the HLS folder over HTTP with byte ranges on a free port: (server, base address). server.shutdown() stops it."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import airplay_spike

    class Handler(BaseHTTPRequestHandler):
        seen = [0]

        def log_message(self, *args):
            pass

        def target(self):
            name = os.path.basename(self.path.split('?')[0])
            path = os.path.join(folder, name)
            return path if name and os.path.isfile(path) else None

        def head(self, path, size, start=0, end=None, ranged=False):
            self.send_response(206 if ranged else 200)
            self.send_header('Content-Type', TYPES.get(os.path.splitext(path)[1].lower(), 'application/octet-stream'))
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Content-Length', str((end if end is not None else size - 1) - start + 1))
            if ranged:
                self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
            self.end_headers()

        def note(self):
            if self.seen[0] < 14:
                self.seen[0] += 1
                log('hls server: %s %s' % (self.command, os.path.basename(self.path.split('?')[0])[:16] or '/'))

        def do_HEAD(self):
            self.note()
            path = self.target()
            if path is None:
                self.send_error(404)
                return
            self.head(path, os.path.getsize(path))

        def do_GET(self):
            self.note()
            path = self.target()
            if path is None:
                self.send_error(404)
                return
            size = os.path.getsize(path)
            span = airplay_spike.parse_range(self.headers.get('Range'), size)
            start, end = span if span else (0, size - 1)
            try:
                self.head(path, size, start, end, bool(span))
                with open(path, 'rb') as handle:
                    handle.seek(start)
                    left = end - start + 1
                    while left > 0:
                        block = handle.read(min(1 << 20, left))
                        if not block:
                            break
                        self.wfile.write(block)
                        left -= len(block)
            except (OSError, ConnectionError):
                pass

    server = ThreadingHTTPServer(('0.0.0.0', 0), Handler)
    threading.Thread(target=server.serve_forever, name='kodi-windows-hls-server', daemon=True).start()
    return server, server.server_address[1]


class StreamConverter(airplay_convert.Converter):
    """Same surface as Converter (the page calls start(), stop(), reads says / copied_hevc / subtitle_count), but start() returns the playlist address after a few seconds."""

    live = True

    def start(self):
        if self.adopt:
            return super().start()      # the service already made (or is making) the whole file: wait for that, as before
        import airplay_prewarm
        unmark = airplay_prewarm.tap_mark(self.source)      # the background run keeps off this source while this one reads it
        try:
            info = self.info or self.facts()
            want = airplay_convert.encoder(self.ffmpeg) if self.h264 else None
            args, self.says, playable = airplay_convert.plan(info, subs='none', h264=want)
            hevc = any((x.get('codec') or '').lower() == 'hevc' for x in info.get('streams') or [] if x.get('kind') == 'video')
            self.encoded, self.copied_hevc = bool(want and hevc), bool(hevc and not want)
            self.log('stream: %s (HLS, the TV starts after %d segments)' % (self.says, CUSHION))
            if not playable:
                return None
            self.process = subprocess.Popen(command(self.ffmpeg, getattr(self, 'local', None) or self.source, args, self.folder), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                            stderr=subprocess.PIPE, creationflags=NO_WINDOW, cwd=self.folder)
            deadline = time.monotonic() + WAIT
            while True:
                made, ended = segments_in(read_playlist(self.folder))
                if made >= CUSHION or ended:
                    break
                if self.cancelled.is_set():
                    self.log('stream: cancelled before the first segments')
                    return None
                if self.process.poll() is not None and not made:
                    self.log('stream: ffmpeg stopped (code %s): %s' % (self.process.returncode, self._error()))
                    return None
                if time.monotonic() > deadline:
                    self.log('stream: no segments after %d s' % WAIT)
                    return None
                time.sleep(0.25)
            self.log('timeline +%.1f s: stream: %d segments made, handing the playlist to the TV' % (self.since(), made))
            self.server, port = serve_folder(self.folder, log=self.log)
            import airplay_spike
            return 'http://%s:%d/index.m3u8' % (airplay_spike.local_address(), port)
        finally:
            unmark()

    def stop(self):
        self.cancelled.set()
        process, self.process = self.process, None
        if process is not None and process.poll() is None:
            try:
                process.kill()
            except Exception:
                pass
        server, self.server = self.server, None
        if server is not None:
            try:
                server.shutdown()
                server.server_close()
            except Exception:
                pass
        if not self.adopt:
            shutil.rmtree(self.folder, ignore_errors=True)

