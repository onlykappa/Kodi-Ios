"""A page that is waiting for something on purpose (an episode list, the download engine) holds the loading circle (owner, 2026-11-30: "after I press Download Season it stops the
loading circle; it should continue until the list shows up"). busy_watchdog closes a circle nobody lowers after 2.5 s; while this hold is fresh it leaves it alone.
The hold expires by itself (MAX seconds), so a page that crashed cannot keep the circle up."""
import time

KEY = 'KodiIOS.BusyHold'
MAX = 90


def hold(window, now=None):
    window.setProperty(KEY, str(time.time() if now is None else now))


def release(window):
    window.clearProperty(KEY)


def held(window, now=None):
    try:
        began = float(window.getProperty(KEY) or 0)
    except (TypeError, ValueError):
        return False
    return 0 <= (time.time() if now is None else now) - began < MAX
