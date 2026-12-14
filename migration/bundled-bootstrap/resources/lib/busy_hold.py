"""A page that is waiting for something on purpose (an episode list, the download engine) holds the loading circle (owner, 2026-11-30: "after I press Download Season it stops the
loading circle; it should continue until the list shows up"). busy_watchdog closes a circle nobody lowers after 2.5 s; while this hold is fresh it leaves it alone.
The hold expires by itself (MAX seconds), so a page that crashed cannot keep the circle up."""
import time

KEY = 'KodiIOS.BusyHold'
WATCH = 'KodiIOS.WatchHold'      # while set (with KEY), the loading dialog shows the get-it page's own backdrop and card (pages.busy_dialog) instead of the circle
MAX = 90


def hold(window, now=None):
    window.clearProperty(WATCH)
    window.clearProperty(SHEET)
    window.clearProperty(FOOT)
    window.setProperty(KEY, str(time.time() if now is None else now))


def release(window):
    window.clearProperty(KEY)
    window.clearProperty(WATCH)
    window.clearProperty(SHEET)
    window.clearProperty(FOOT)


SHEET = 'KodiIOS.SheetHolds'        # while set, the loading dialog draws nothing: the quality sheet is the screen (pages.busy_dialog)
FOOT = 'KodiIOS.WatchHold.Foot'      # the get-it copy's last line; empty = "Finding sources…"
NAMES = ('busydialognocancel', 'busydialog')


def sheet_holds(window, close=None):
    """A quality was chosen and the quality sheet stays on screen until the picture (owner, 2026-12-14: its pressed row turns and says Opening; no other card): the get-it copy goes
    (WatchHold), the loading dialog draws nothing (SHEET) and is closed (`close(name)`), so nothing covers the sheet. `release` and `sheet_free` undo it."""
    window.clearProperty(WATCH)
    window.clearProperty(FOOT)
    window.setProperty(SHEET, '1')
    for name in NAMES:
        try:
            if close:
                close(name)
        except Exception:
            pass


def sheet_free(window):
    window.clearProperty(SHEET)


def foot(window, text):
    """The get-it copy's last line (no quality sheet to show the state: Best match plays by itself): "Opening…" instead of "Finding sources…". False when there is no copy on screen."""
    if not window.getProperty(WATCH):
        return False
    window.setProperty(FOOT, str(text))
    return True


def held(window, now=None):
    try:
        began = float(window.getProperty(KEY) or 0)
    except (TypeError, ValueError):
        return False
    return 0 <= (time.time() if now is None else now) - began < MAX
