"""Keeps Elementum's torrent engine quiet when no peer-to-peer video is playing (owner, 2026-12-06: "when I tap a show on p2p it will start and when I exit the show it will end").

The engine is Go code loaded into Kodi; it cannot be unloaded or started a second time in the same session (elementum_engine), so "ending" it means pausing its whole session: no peers, no
DHT traffic, no downloading. Its own routes do that (`/torrents/pause`, `/torrents/resume`). wake() before a peer-to-peer play, rest() when the picture closes or the attempt fails.
The new threads it costs while idle are the only thing left; the next search logs how many are alive (ISSUE-657)."""
import threading
import urllib.request

BASE = 'http://127.0.0.1:18220/torrents/'


def call(route, open_url=urllib.request.urlopen, log=lambda text: None):
    """True when the engine answered. Never raises (an engine that is not running has nothing to pause)."""
    try:
        open_url(BASE + route, timeout=3).close()
        log('p2p engine: %s' % route)
        return True
    except Exception as error:
        log('p2p engine: %s not sent (%s)' % (route, type(error).__name__))
        return False


def wake(open_url=urllib.request.urlopen, log=lambda text: None):
    return call('resume', open_url, log)


def rest(open_url=urllib.request.urlopen, log=lambda text: None):
    return call('pause', open_url, log)


def rest_when_done(is_playing, aborted, open_url=urllib.request.urlopen, log=lambda text: None, wait_start=90, tick=1.0, sleep=None):
    """Blocks: waits for the video to start (up to wait_start seconds), then for it to end, then pauses the engine. Returns True when it paused it."""
    import time
    sleep = sleep or (lambda seconds: aborted(seconds))      # aborted(seconds) waits and returns True when Kodi is closing
    waited = 0.0
    while not is_playing():
        if sleep(tick) or waited >= wait_start:
            return rest(open_url, log) if waited >= wait_start else False
        waited += tick
    while is_playing():
        if sleep(tick):
            return False
    return rest(open_url, log)


def watch(xbmc, log=lambda text: None):
    """Starts the waiting above on its own thread inside Kodi."""
    monitor = xbmc.Monitor()

    def work():
        rest_when_done(lambda: xbmc.Player().isPlaying(), monitor.waitForAbort, log=log)
    try:
        threading.Thread(target=work, daemon=True).start()
    except RuntimeError:
        rest(log=log)      # no thread to wait on: rest it now rather than leave it running
