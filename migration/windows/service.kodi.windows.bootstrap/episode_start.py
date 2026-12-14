"""The Episodes list opens on the first episode not watched yet (item D, owner 2026-12-14: "the list opens with episode 1 or the first unwatched visible").

Control 60 is the page's episode list. Once it has rows, this puts its cursor on the first row with no play count, without taking focus (Control.Move moves the cursor of a list that does not
have focus; the title block keeps focus), so the first Down or a click on the list starts at the row the person wants. It acts once per list (folder and row count), never while the list has
focus, and never when every episode is watched (the cursor stays on row 1). Logs one line per list: how many rows and the row chosen (numbers only). Compatible with Kodi's embedded Python 3.8.
"""
import time

LIST = 60
LIMIT = 400


def first_unwatched(counts):
    """Index of the first row whose play count is empty or 0; 0 when every row is watched or there are none."""
    for index, value in enumerate(counts):
        if str(value or '0').strip() in ('0', ''):
            return index
    return 0


def run(xbmc, monitor, log, clock=time.monotonic):
    """Never raises. Looks twice a second."""
    done = None
    while not monitor.waitForAbort(0.5):
        try:
            if not xbmc.getCondVisibility('Window.IsActive(videos) + Control.IsVisible(%d)' % LIST):
                done = None if not xbmc.getCondVisibility('Window.IsActive(videos)') else done
                continue
            try:
                rows = int(xbmc.getInfoLabel('Container(%d).NumItems' % LIST) or 0)
            except ValueError:
                rows = 0
            if rows <= 0 or xbmc.getCondVisibility('Container(%d).IsUpdating | Control.HasFocus(%d)' % (LIST, LIST)):
                continue
            key = (xbmc.getInfoLabel('Container(%d).FolderPath' % LIST), rows)
            if key == done:
                continue
            done = key
            counts = [xbmc.getInfoLabel('Container(%d).ListItemAbsolute(%d).PlayCount' % (LIST, i)) for i in range(min(rows, LIMIT))]
            index = first_unwatched(counts)
            log('Kodi Windows episodes: %d rows, cursor on row %d' % (rows, index + 1))
            if index:
                xbmc.executebuiltin('Control.Move(%d,%d)' % (LIST, index))
        except Exception as error:
            log('Kodi Windows episodes: ' + type(error).__name__)
            monitor.waitForAbort(5)
