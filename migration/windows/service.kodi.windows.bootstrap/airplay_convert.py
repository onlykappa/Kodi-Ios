"""Streamed shows and movies for an AirPlay TV (owner, 2026-12-14: "airplay a stream still doesn't work, that's a major bug").

Cause, measured on build 148 with Black Clover S2E10 from the debrid cache sent to Bedroom (2): the link is a Matroska file (HEVC Main 10 + AAC, served as
application/octet-stream). The relay passed the bytes through untouched, the TV asked for the head, then the whole file and the tail, closed the connections after
16 MB and sat in "loading" for 240 s without ever playing. The same picture remuxed into an MP4 (hvc1 tag, index at the front) played on the same TV 2 s after it was sent.

An AirPlay TV plays MP4 / MOV / HLS, not Matroska, AVI or MPEG-TS. This module sniffs the container and, when it is not an MP4, remuxes with the packaged ffmpeg into
HLS with fragmented MP4 segments, written while the TV watches: picture is copied (HEVC gets the hvc1 tag the TV needs, H.264 is copied; anything else is encoded to H.264),
sound is copied when it is AAC and made into stereo AAC otherwise. A first try with HLS segments failed on the same TV: it fetched the playlist and the init segment over and over and never asked for a media segment.
The remux waits for the link to warm up (about 40 s on a debrid link, then it runs at the line speed), so the TV is sent the file when it is whole.
Subtitles (owner, 2026-12-14: "subtitles are missing"): the first version dropped them (-sn). The TV shows an MP4's text tracks (tx3g / mov_text) in its own subtitle menu (the TV remote),
so every text track of the source (ASS/SSA, SubRip, WebVTT) is converted to mov_text and kept, with its language tag; the styling of ASS is lost, the words and timing stay. Picture-based tracks
(PGS, DVD) cannot become text: when ffmpeg refuses them the remux is run again with the text tracks only, found with `ffmpeg -i`. The log says how many tracks the file ended with and their languages.
Nothing is kept: the folder is removed when the play ends. Addresses and names never go to the log."""
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

MP4_BOXES = (b'ftyp', b'moov', b'mdat', b'free', b'wide', b'skip')   # the first box of an MP4 / MOV
TEXT_SUBS = ('ass', 'ssa', 'subrip', 'srt', 'webvtt', 'mov_text', 'text')   # codecs that become mov_text
ENGLISH_DEFAULT = ['-disposition:s', '0', '-disposition:s:m:language:eng', 'default']   # only the English track is marked default (the TV lists every track; this one is the one it offers first)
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
    if bytes(head[:7]) == b'#EXTM3U':
        return False      # an HLS playlist is a stream, not a file: never remuxed (a live game has no end)
    return bool(head) and not is_mp4(head)


def plan(info, subs='all'):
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
    if subs == 'all':
        args += ['-map', '0:s?', '-c:s', 'mov_text'] + ENGLISH_DEFAULT
    elif subs == 'text':
        kept = [x['index'] for x in streams if x.get('kind') == 'subtitle' and x.get('codec') in TEXT_SUBS]
        for index in kept:
            args += ['-map', '0:%d' % index]
        if kept:
            args += ['-c:s', 'mov_text'] + ENGLISH_DEFAULT
    return args, '%s picture %s, sound %s' % ('copied' if codec in ('hevc', 'h264') else 'encoded', codec or '?', ((audio or {}).get('codec') or 'none')), True


class Converter(object):
    """One per play: start() remuxes and returns the address for the TV (or None), stop() ends ffmpeg and removes the file."""

    def __init__(self, source, ffmpeg, log=None, address=None, since=None, info=None, english=None):
        self.english = english      # () -> (file name, subtitle bytes) of an English subtitle from the app's subtitle source, or None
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
        if not self._run(args, out):
            if self.cancelled.is_set() or not self.refused:
                return None
            args, says, playable = plan(self.facts(), subs='text')      # a picture-based subtitle track (PGS, DVD) cannot become text: run again with the text tracks only
            self.log('convert: subtitle track refused, again with the text tracks only')
            if not self._run(args, out):
                return None
        self.log('timeline +%.1f s: convert: file ready, %d MB' % (self.since(), os.path.getsize(out) // (1024 * 1024)))
        languages = self._report(out)
        if not any(x in ('eng', 'en') for x in languages):
            self._add_english(out)
        from airplay_spike import serve_file
        self.server, url = serve_file(out)
        return url

    def _run(self, args, out):
        """One ffmpeg run to `out`; True when the file is whole. self.refused says a subtitle track was the reason it stopped."""
        self.refused = False
        command = [self.ffmpeg, '-y', '-hide_banner', '-loglevel', 'error', '-i', self.source] + args + ['-dn', '-movflags', '+faststart', out]
        self.process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
        deadline = time.monotonic() + LIMIT
        while self.process.poll() is None:
            if self.cancelled.is_set() or time.monotonic() > deadline:
                self.log('convert: %s' % ('cancelled' if self.cancelled.is_set() else 'gave up after %d s' % LIMIT))
                return False
            time.sleep(0.25)
        if self.process.returncode != 0 or not os.path.isfile(out) or os.path.getsize(out) < 1000:
            said = self._error()
            self.refused = 'ubtitle' in said and any('-c:s' == x for x in args)
            self.log('convert: ffmpeg stopped (code %s): %s' % (self.process.returncode, said))
            return False
        return True

    def _error(self):
        try:
            return re.sub(r'https?://\S+', '<link>', (self.process.stderr.read() or b'').decode('utf-8', 'replace')[-200:])
        except Exception:
            return ''

    def _report(self, out):
        """The log says how many subtitle tracks the file has and their languages (never names or links)."""
        try:
            import windows_convert
            done = subprocess.run([self.ffmpeg, '-hide_banner', '-i', out], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30, creationflags=NO_WINDOW)
            subs = [x for x in windows_convert.parse_info(done.stderr or '')['streams'] if x['kind'] == 'subtitle']
            self.log('convert: %d subtitle track(s) in the file%s' % (len(subs), (' (%s)' % ', '.join(x['language'] or '?' for x in subs[:12])) if subs else ''))
            self.subtitle_count = len(subs)
            return [x['language'] for x in subs]
        except Exception:
            return []

    subtitle_count = 0
    english_state = 'in the file'      # 'in the file', 'added from the subtitle source', 'none found', 'no key'

    def _add_english(self, out):
        """The file has no English track: one is fetched from the app's subtitle source (SubDL / OpenSubtitles, a free key the owner pastes on the PC), converted and added as the default track."""
        if self.english is None:
            self.english_state = 'none found'
            return
        try:
            got = self.english()
        except Exception as error:
            self.log('convert: english subtitle lookup failed (%s)' % type(error).__name__)
            got = 'error'
        if got in (None, 'error') or got == 'no key':
            self.english_state = 'no key' if got == 'no key' else 'none found'
            self.log('convert: no English subtitles: %s' % self.english_state)
            return
        name, data = got
        extension = name.rsplit('.', 1)[-1].lower() if '.' in name else 'srt'
        sub = os.path.join(self.folder, 'english.' + ('vtt' if extension == 'vtt' else 'srt'))
        with open(sub, 'wb') as handle:
            handle.write(data)
        count = self.subtitle_count
        joined = os.path.join(self.folder, 'joined.mp4')
        command = [self.ffmpeg, '-y', '-hide_banner', '-loglevel', 'error', '-i', out, '-i', sub, '-map', '0', '-map', '1', '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'mov_text',
                   '-metadata:s:s:%d' % count, 'language=eng', '-disposition:s', '0', '-disposition:s:%d' % count, 'default', '-movflags', '+faststart', joined]
        done = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600, creationflags=NO_WINDOW)
        if done.returncode == 0 and os.path.isfile(joined) and os.path.getsize(joined) > 1000:
            os.replace(joined, out)
            self.subtitle_count = count + 1
            self.english_state = 'added from the subtitle source'
            self.log('convert: English subtitles added from the subtitle source (%d bytes)' % len(data))
        else:
            self.english_state = 'none found'
            self.log('convert: could not add the English subtitles (code %s)' % done.returncode)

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
