"""AirPlay sending, a spike (not the finished feature): can the Windows edition send a video to an Apple TV or another AirPlay TV?

Runs from Settings > Tools and help > AirPlay test (RunScript(service.kodi.windows.bootstrap,airplayspike)). It uses pyatv, unpacked by scripts/windows_airplay_libs.py into lib_airplay
(Windows wheels for Kodi's Python 3.8). Steps: load the library, look for AirPlay devices on the network, let the person pick one, pair with a PIN if the TV asks (the key is kept
in this add-on's data folder, never logged), then send either Apple's public sample stream or a video file from this PC (served over the local network with byte ranges). Every step
writes one log line ("Kodi Windows airplay spike: ...") with counts, timings and error names only: no device names, addresses or keys. Compatible with Kodi's embedded Python 3.8.
"""
import asyncio
import json
import os
import socket
import sys
import threading
import time

SAMPLE = 'https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_4x3/bipbop_4x3_variant.m3u8'
PLAY_SECONDS = 20
SCAN_SECONDS = 6


def local_address():
    """The address of this PC on the network the TV is on (a UDP 'connect' sends nothing)."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(('10.255.255.255', 1))
        return probe.getsockname()[0]
    except OSError:
        return '127.0.0.1'
    finally:
        probe.close()


def parse_range(header, size):
    """(start, end) from a 'bytes=a-b' header for a file of `size` bytes, or None when there is no usable range."""
    if not header or not header.startswith('bytes='):
        return None
    first, _, last = header[6:].split(',')[0].partition('-')
    try:
        if first == '':
            length = int(last)
            return max(0, size - length), size - 1
        start = int(first)
        end = int(last) if last else size - 1
    except ValueError:
        return None
    if start >= size or start > end:
        return None
    return start, min(end, size - 1)


def serve_file(path):
    """Serve one file over HTTP with byte ranges on a free port. Returns (server, url); server.shutdown() stops it."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    size = os.path.getsize(path)
    kind = 'video/mp4' if path.lower().endswith(('.mp4', '.m4v')) else 'video/x-matroska' if path.lower().endswith('.mkv') else 'application/octet-stream'

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_HEAD(self):
            self.send_response(200)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(size))
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()

        def do_GET(self):
            span = parse_range(self.headers.get('Range'), size)
            start, end = span if span else (0, size - 1)
            self.send_response(206 if span else 200)
            self.send_header('Content-Type', kind)
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(end - start + 1))
            if span:
                self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
            self.end_headers()
            try:
                with open(path, 'rb') as handle:
                    handle.seek(start)
                    left = end - start + 1
                    while left > 0:
                        chunk = handle.read(min(65536, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)
            except OSError:
                pass

    server = ThreadingHTTPServer(('0.0.0.0', 0), Handler)
    threading.Thread(target=server.serve_forever, name='kodi-windows-airplay-file', daemon=True).start()
    return server, 'http://%s:%d/video' % (local_address(), server.server_address[1])


def run():
    import xbmc
    import xbmcgui
    import xbmcaddon
    import xbmcvfs
    log = lambda text: xbmc.log('Kodi Windows airplay spike: ' + text, xbmc.LOGINFO)
    dialog = xbmcgui.Dialog()
    here = xbmcvfs.translatePath(xbmcaddon.Addon('service.kodi.windows.bootstrap').getAddonInfo('path'))
    folder = 'py%d%d' % sys.version_info[:2]          # the libraries are packed per Python minor version (windows_airplay_libs.py)
    lib = os.path.join(here, 'lib_airplay', folder)
    log('Python %s, looking for %s' % (sys.version.split()[0], folder))
    if not os.path.isdir(lib):
        log('no AirPlay library for this Python in the package (have: %s)' % ', '.join(sorted(os.listdir(os.path.join(here, 'lib_airplay')))) if os.path.isdir(os.path.join(here, 'lib_airplay')) else 'no lib_airplay folder')
        dialog.ok('AirPlay test', 'This build has no AirPlay library for Python %d.%d.' % sys.version_info[:2])
        return
    if lib not in sys.path:
        sys.path.insert(0, lib)
    began = time.monotonic()
    try:
        import pyatv
        from pyatv.const import Protocol
        log('library loaded: pyatv %s in %.1f s, Python %s' % (getattr(pyatv, '__version__', '?'), time.monotonic() - began, sys.version.split()[0]))
    except Exception as error:   # the whole point of the spike: say which module could not load
        log('library did not load: %s %s' % (type(error).__name__, str(error)[:300]))
        dialog.ok('AirPlay test', 'The AirPlay library did not load: %s %s' % (type(error).__name__, str(error)[:160]))
        return
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    profile = xbmcvfs.translatePath('special://profile/addon_data/service.kodi.windows.bootstrap/')
    keys_file = os.path.join(profile, 'airplay_keys.json')

    def keys():
        try:
            with open(keys_file, encoding='utf-8') as handle:
                return json.load(handle)
        except (OSError, ValueError):
            return {}

    def save_key(identifier, credentials):
        found = keys()
        found[identifier] = credentials
        os.makedirs(profile, exist_ok=True)
        with open(keys_file, 'w', encoding='utf-8') as handle:
            json.dump(found, handle)

    began = time.monotonic()
    try:
        found = loop.run_until_complete(pyatv.scan(loop, timeout=SCAN_SECONDS, protocol={Protocol.AirPlay}))
    except Exception as error:
        log('scan failed: %s %s' % (type(error).__name__, str(error)[:160]))
        dialog.ok('AirPlay test', 'Looking for TVs failed: %s' % type(error).__name__)
        return
    models = [str(getattr(getattr(c, 'device_info', None), 'model', '?')) for c in found]
    log('scan: %d AirPlay devices in %.1f s, models %s' % (len(found), time.monotonic() - began, ', '.join(models)))
    if not found:
        dialog.ok('AirPlay test', 'No AirPlay TV was found on this network. The TV and this PC must be on the same network (not a guest network).')
        return
    picked = dialog.select('Send to which TV?', [c.name for c in found])
    if picked < 0:
        return
    conf = found[picked]
    what = dialog.select('What to send?', ['Apple sample stream (needs internet on the TV)', 'A video file from this PC'])
    if what < 0:
        return
    server = None
    if what == 0:
        url = SAMPLE
    else:
        path = dialog.browse(1, 'Choose a video (an .mp4 with H.264 video and AAC audio works best)', 'video')
        if not path:
            return
        server, url = serve_file(path)
        log('serving a file of %.0f MB on this PC' % (os.path.getsize(path) / 1e6))

    async def attempt(paired):
        identifier = str(conf.identifier)
        saved = keys().get(identifier)
        if saved:
            conf.set_credentials(Protocol.AirPlay, saved)
        atv = await pyatv.connect(conf, loop)
        try:
            started = time.monotonic()
            await atv.stream.play_url(url)
            log('play_url sent, playing for %d s' % PLAY_SECONDS)
            await asyncio.sleep(PLAY_SECONDS)
            try:
                await atv.remote_control.stop()
            except Exception as error:
                log('stop: %s' % type(error).__name__)
            log('finished after %.1f s' % (time.monotonic() - started))
        finally:
            atv.close()

    async def pair():
        pairing = await pyatv.pair(conf, Protocol.AirPlay, loop)
        await pairing.begin()
        pin = dialog.numeric(0, 'Enter the PIN the TV shows')
        if not pin:
            await pairing.close()
            return False
        pairing.pin(int(pin))
        await pairing.finish()
        ok = bool(pairing.has_paired)
        if ok:
            save_key(str(conf.identifier), pairing.service.credentials)
        await pairing.close()
        log('pairing %s' % ('worked' if ok else 'did not work'))
        return ok

    try:
        try:
            loop.run_until_complete(attempt(False))
        except Exception as error:
            name = type(error).__name__
            log('first try failed: %s %s' % (name, str(error)[:160]))
            if name in ('AuthenticationError', 'PairingError', 'NoCredentialsError', 'BackOffError') or 'auth' in name.lower() or 'credential' in name.lower() or 'pair' in str(error).lower():
                if loop.run_until_complete(pair()):
                    loop.run_until_complete(attempt(True))
            else:
                dialog.ok('AirPlay test', 'Sending failed: %s' % name)
        else:
            dialog.notification('AirPlay test', 'Finished. Please tell the tester what the TV showed.', xbmcgui.NOTIFICATION_INFO, 5000)
    except Exception as error:
        log('failed: %s %s' % (type(error).__name__, str(error)[:160]))
        dialog.ok('AirPlay test', 'Sending failed: %s' % type(error).__name__)
    finally:
        if server is not None:
            server.shutdown()
        try:
            loop.close()
        except Exception:
            pass
