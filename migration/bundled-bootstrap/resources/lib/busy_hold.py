"""A page that is waiting for something on purpose (an episode list, the download engine) holds the loading circle (owner, 2026-11-30: "after I press Download Season it stops the
loading circle; it should continue until the list shows up"). busy_watchdog closes a circle nobody lowers after 2.5 s; while this hold is fresh it leaves it alone.
The hold expires by itself (MAX seconds), so a page that crashed cannot keep the circle up."""
import time

KEY = 'KodiIOS.BusyHold'
WATCH = 'KodiIOS.WatchHold'      # while set (with KEY), the loading dialog shows the get-it page's own backdrop and card (pages.busy_dialog) instead of the circle
MAX = 90


def hold(window, now=None):
    window.clearProperty(WATCH)
    window.setProperty(KEY, str(time.time() if now is None else now))


def release(window):
    window.clearProperty(KEY)
    window.clearProperty(WATCH)
    for name in OPEN_KEYS:
        window.clearProperty(name)


OPEN_KEYS = ('IOSOpen.Title', 'IOSOpen.Source', 'IOSOpen.Stage', 'IOSOpen.Slow')   # what the "Opening <title>" card of the loading dialog reads (pages.busy_dialog)


def opening(window, title, source=''):
    """A quality was chosen and the play is opening (owner, 2026-12-14: after the quality pick the screen was still the get-it page saying "Finding sources..."): drop the get-it
    copy and name the title, so the loading dialog draws its "Opening <title>" card. Nothing sets IOSOpen.* before this. `release` clears it again. False when there is no title."""
    if not title:
        return False
    window.clearProperty(WATCH)
    window.setProperty('IOSOpen.Title', str(title))
    window.setProperty('IOSOpen.Source', str(source or ''))
    return True


def held(window, now=None):
    try:
        began = float(window.getProperty(KEY) or 0)
    except (TypeError, ValueError):
        return False
    return 0 <= (time.time() if now is None else now) - began < MAX
