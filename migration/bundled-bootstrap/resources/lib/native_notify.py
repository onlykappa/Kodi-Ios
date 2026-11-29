"""Real iPhone notifications: a banner on the lock screen and in Notification Center, shown by iOS even while Kodi is closed.

Kodi cannot post one itself, so the app's native framework (KodiGlassBar r8, migration/glassbar-ios) has four functions this module calls through ctypes, as addon_zip.py does for
the Files picker: kodi_notify_ask (iOS asks the person once), kodi_notify_status, kodi_notify_post(id, title, text, epoch) and kodi_notify_cancel(id). A post with a time in the
future is kept by iOS and shown then, which is how an episode's air date or a game's start still alerts with Kodi closed. A build without the framework r8 does nothing here: every
function returns False / None and the in-app notices and toasts carry on as before.
"""
import datetime
import hashlib
import time

NOT_ASKED, ALLOWED, REFUSED, ASKING = 0, 1, 2, 3
WORDS = {NOT_ASKED: 'not asked yet', ALLOWED: 'allowed', REFUSED: 'refused in iPhone Settings', ASKING: 'waiting for your answer'}
_lib = [None, False]   # (library, looked)


def library(xbmcvfs=None):
    """The framework with the notification functions bound, or None (older framework, no framework, or outside Kodi)."""
    if _lib[1]:
        return _lib[0]
    _lib[1] = True
    try:
        import ctypes
        if xbmcvfs is None:
            import xbmcvfs
        import glassbar
        path = glassbar.library_path(xbmcvfs.translatePath('special://xbmc/'))
        lib = glassbar.load(path) if path else None
        if lib is None or not all(hasattr(lib, name) for name in ('kodi_notify_ask', 'kodi_notify_status', 'kodi_notify_post', 'kodi_notify_cancel')):
            return None
        lib.kodi_notify_ask.argtypes = []
        lib.kodi_notify_ask.restype = None
        lib.kodi_notify_status.argtypes = []
        lib.kodi_notify_status.restype = ctypes.c_int
        lib.kodi_notify_post.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double]
        lib.kodi_notify_post.restype = ctypes.c_int
        lib.kodi_notify_cancel.argtypes = [ctypes.c_char_p]
        lib.kodi_notify_cancel.restype = None
        _lib[0] = lib
    except Exception:
        _lib[0] = None
    return _lib[0]


def use(lib):
    """Use this library (tests); None forgets it."""
    _lib[0], _lib[1] = lib, lib is not None


def available():
    return library() is not None


def status():
    """NOT_ASKED, ALLOWED, REFUSED or ASKING; None without the framework."""
    lib = library()
    if lib is None:
        return None
    try:
        return int(lib.kodi_notify_status())
    except Exception:
        return None


def ask():
    """iOS shows its "Allow notifications?" question (only the first time; later it just answers). False without the framework."""
    lib = library()
    if lib is None:
        return False
    try:
        lib.kodi_notify_ask()
        return True
    except Exception:
        return False


def ident_for(*parts):
    """A short stable identifier from text (a title and a time), for a notification that has no better one."""
    return hashlib.sha1('|'.join(str(p) for p in parts).encode('utf-8')).hexdigest()[:20]


def send(title, text, when=0, ident=''):
    """Show a notification at `when` (epoch seconds; 0 or past: now). The first one asks iOS for permission. A second post with the same ident replaces the first.
    True when it was handed to iOS (not when it was shown: iOS shows it only if the person allowed notifications)."""
    lib = library()
    if lib is None or not (title or text):
        return False
    try:
        if int(lib.kodi_notify_status()) == NOT_ASKED:
            lib.kodi_notify_ask()
        ident = ident or ident_for(title, text, when)
        return int(lib.kodi_notify_post(ident.encode('utf-8'), str(title or '').encode('utf-8'), str(text or '').encode('utf-8'), float(when or 0))) == 1
    except Exception:
        return False


def cancel(ident):
    lib = library()
    if lib is None or not ident:
        return False
    try:
        lib.kodi_notify_cancel(ident.encode('utf-8'))
        return True
    except Exception:
        return False


def morning(day, hour=9):
    """Epoch seconds of `hour`:00 on a calendar day in the phone's own time zone (an episode's air date carries no time)."""
    if isinstance(day, str):
        day = datetime.date.fromisoformat(day)
    return time.mktime((day.year, day.month, day.day, hour, 0, 0, 0, 0, -1))
