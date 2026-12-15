"""Streamed shows and movies for an AirPlay TV (owner, 2026-12-14: "airplay a stream still doesn't work, that's a major bug").

Cause, measured on build 148 with Black Clover S2E10 from the debrid cache sent to Bedroom (2): the link is a Matroska file (HEVC Main 10 + AAC, served as
application/octet-stream). The relay passed the bytes through untouched, the TV asked for the head, then the whole file and the tail, closed the connections after
16 MB and sat in "loading" for 240 s without ever playing. The same picture remuxed into an MP4 (hvc1 tag, index at the front) played on the same TV 2 s after it was sent.

An AirPlay TV plays MP4 / MOV / HLS, not Matroska, AVI or MPEG-TS. This module sniffs the container and, when it is not an MP4, remuxes with the packaged ffmpeg into
HLS with fragmented MP4 segments, written while the TV watches: picture is copied (HEVC gets the hvc1 tag the TV needs, H.264 is copied; anything else is encoded to H.264),
sound is copied when it is AAC and made into stereo AAC otherwise. A first try with HLS segments failed on the same TV: it fetched the playlist and the init segment over and over and never asked for a media segment.
The remux waits for the link to warm up (about 40 s on a debrid link, then it runs at the line speed), so the TV is sent the file when it is whole.
Nothing is kept: the folder is removed when the play ends. Addresses and names never go to the log."""
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

MP4_BOXES = (b'ftyp', b'moov', b'mdat', b'free', b'wide', b'skip')   # the first box of an MP4 / MOV
LIMIT = 900               # seconds the remux may take before it is given up (a very large file on a slow link)
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def is_mp4(head):
    """True when the first bytes are an MP4 / MOV box header (an ISO base media file: the TV reads it as it is)."""
    return len(head) >= 8 and bytes(head[4:8]) in MP4_BOXES


def sniff(source, timeout=15):
    """The first 16 bytes of a web link (Range request) or a file; b'' when they cannot be read."""
    try:
        if os.path.isfile(source):
            with open(source, 'rb') as handle:
                return handle.read(16)
        import urllib.request
        request = urllib.request.Request(source, headers={'Range': 'bytes=0-15', 'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return reply.read(16)
    except Exception:
        return b''


def needs_convert(source, read=sniff):
    """True when the TV cannot play this source as it is: the first bytes are known and are not an MP4 / MOV."""
    head = read(source)
    return bool(head) and not is_mp4(head)


def plan(info):
    """ffmpeg options for the picture and sound of a file whose `ffmpeg -i` facts (windows_convert.parse_info) are given: (arguments, says, playable)."""
    streams = info.get('streams') or []
    video = next((s for s in streams if s.get('kind') == 'video' and s.get('codec') not in ('mjpeg', 'png', 'bmp')), None)
    audio = next((s for s in streams if s.get('kind') == 'audio'), None)
    if video is None:
        return [], 'no picture', False
    codec = (video.get('codec') or '').lower()
    args = ['-map', '0:v:0']
    if codec == 'hevc':
        args += ['-c:v', 'copy', '-tag:v', 'hvc1']
    elif codec == 'h264':
        args += ['-c:v', 'copy']
    else:
        args += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p']
    if audio is not None:
        args += ['-map', '0:a:0']
        if (audio.get('codec') or '').lower() == 'aac':
            args += ['-c:a', 'copy']
        else:
            args += ['-c:a', 'aac', '-b:a', '192k', '-ac', '2']
    return args, '%s picture %s, sound %s' % ('copied' if codec in ('hevc', 'h264') else 'encoded', codec or '?', ((audio or {}).get('codec') or 'none')), True


class Converter(object):
    """One per play: start() remuxes and returns the address for the TV (or None), stop() ends ffmpeg and removes the file."""

    def __init__(self, source, ffmpeg, log=None, address=None, since=None, info=None):
        self.source, self.ffmpeg, self.log = source, ffmpeg, log or (lambda text: None)
        self.began = time.monotonic()
        self.since = since or (lambda: time.monotonic() - self.began)
        self.address, self.info = address, info
        self.folder = tempfile.mkdtemp(prefix='kodi-windows-cast-')
        self.process = self.server = None
        self.says = ''
        self.cancelled = threading.Event()

    def facts(self):
        """`ffmpeg -i` of the source: the duration and the streams (windows_convert.parse_info). Only used when Kodi's own codec labels are missing."""
        import windows_convert
        done = subprocess.run([self.ffmpeg, '-hide_banner', '-i', self.source], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60,
                              creationflags=NO_WINDOW)
        return windows_convert.parse_info(done.stderr or '')

    def start(self):
        info = self.info or self.facts()
        args, self.says, playable = plan(info)
        self.log('convert: %s' % self.says)
        if not playable:
            return None
        out = os.path.join(self.folder, 'video.mp4')
        command = [self.ffmpeg, '-y', '-hide_banner', '-loglevel', 'error', '-i', self.source] + args + ['-sn', '-dn', '-movflags', '+faststart', out]
        self.process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
        deadline = time.monotonic() + LIMIT
        while self.process.poll() is None:
            if self.cancelled.is_set() or time.monotonic() > deadline:
                self.log('convert: %s' % ('cancelled' if self.cancelled.is_set() else 'gave up after %d s' % LIMIT))
                return None
            time.sleep(0.25)
        if self.process.returncode != 0 or not os.path.isfile(out) or os.path.getsize(out) < 100000:
            self.log('convert: ffmpeg stopped (code %s): %s' % (self.process.returncode, self._error()))
            return None
        self.log('timeline +%.1f s: convert: file ready, %d MB' % (self.since(), os.path.getsize(out) // (1024 * 1024)))
        from airplay_spike import serve_file
        self.server, url = serve_file(out)
        return url

    def _error(self):
        try:
            return re.sub(r'https?://\S+', '<link>', (self.process.stderr.read() or b'').decode('utf-8', 'replace')[-200:])
        except Exception:
            return ''

    stats = None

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
        shutil.rmtree(self.folder, ignore_errors=True)
        self.log('convert: stopped')
