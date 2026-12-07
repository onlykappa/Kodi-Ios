"""Kodi's own debug logging, switched on only while a play or a peer attempt is running (owner, 2026-12-07: "add everything", and 2026-12-06: no debug noise all day).

`want(...)` (plugin script or service) turns debug logging and the components that explain a slow open (FFmpeg, video, A/V timing, curl) on for `seconds`, and writes a
marker file; the service's `step()` turns them off again when the time is up, and at the next start if the app was cut off while it was on. If the person has debug
logging on themselves it is never touched. Pure apart from the callables it is given."""
import json
import time

SHOWLOG = 'debug.showloginfo'
EXTRA = 'debug.extralogging'
LEVELS = 'debug.setextraloglevel'
COMPONENTS = [64, 128, 32768, 262144]       # curl, FFmpeg, video, A/V timing (xbmc/commons/ilog.h: 1 << (5 + n))
MARKER = 'debug_window.json'
DEADLINE = 'KodiIOS.DebugUntil'


def _get(rpc, setting):
    return ((rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'Settings.GetSettingValue', 'params': {'setting': setting}}) or {}).get('result') or {}).get('value')


def _set(rpc, setting, value):
    rpc({'jsonrpc': '2.0', 'id': 2, 'method': 'Settings.SetSettingValue', 'params': {'setting': setting, 'value': value}})


def want(rpc, home, folder, seconds, log=lambda text: None, now=time.time):
    """-> 'on' (switched on now), 'extended' (already on by this window), 'user' (the person has it on: left alone) or 'failed'."""
    try:
        until = now() + seconds
        marker = folder / MARKER
        if marker.exists():
            home.setProperty(DEADLINE, '%.1f' % max(until, float(home.getProperty(DEADLINE) or 0)))
            return 'extended'
        if _get(rpc, SHOWLOG):
            return 'user'
        before = {'extra': bool(_get(rpc, EXTRA)), 'levels': _get(rpc, LEVELS) or []}
        folder.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps(before))
        _set(rpc, SHOWLOG, True)
        _set(rpc, EXTRA, True)
        _set(rpc, LEVELS, COMPONENTS)
        home.setProperty(DEADLINE, '%.1f' % until)
        log('Kodi iOS debug window: Kodi debug logging on for %d s (FFmpeg, video, A/V timing, curl)' % seconds)
        return 'on'
    except Exception as error:
        log('Kodi iOS debug window: not switched on (%s)' % type(error).__name__)
        return 'failed'


def restore(rpc, home, folder, log=lambda text: None):
    """Back to what the person had. True when something was switched back."""
    marker = folder / MARKER
    try:
        if not marker.exists():
            return False
        try:
            before = json.loads(marker.read_text() or '{}')
        except ValueError:
            before = {}
        _set(rpc, LEVELS, before.get('levels') or [])
        _set(rpc, EXTRA, bool(before.get('extra')))
        _set(rpc, SHOWLOG, False)
        marker.unlink()
        home.clearProperty(DEADLINE)
        log('Kodi iOS debug window: Kodi debug logging off again')
        return True
    except Exception as error:
        log('Kodi iOS debug window: not switched off (%s)' % type(error).__name__)
        return False


def step(rpc, home, folder, log=lambda text: None, now=time.time, busy=lambda: False):
    """The service's every-few-seconds check. -> seconds until it wants to run again."""
    try:
        if (folder / MARKER).exists():
            until = float(home.getProperty(DEADLINE) or 0)
            if now() >= until and not busy():
                restore(rpc, home, folder, log)
    except Exception:
        pass
    return 3
