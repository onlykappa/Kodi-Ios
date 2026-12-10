"""The first-open "Getting Kodi ready" screen on Windows, driven by what actually happens (compatible with Kodi's embedded Python 3.8).

The phone's service drives the shared screen (getting_ready.Screen) from its own set-up stages; Windows does not run that service.
This does the same from the Windows stages: the app files are checked, the add-ons and TMDb Helper players are set up, then the
loader waits until Home has really loaded its first row (hero art and details come from TMDb Helper) and the next rows have items.
Every wait has a limit, so a slow or offline start never keeps the screen up for good. The cover is taken off at the end."""
import time

STAGES = {   # percent, words: the shared screen's own words, in the order Windows does the work
    'win_check': (10, 'Checking the app files'),
    'win_addons': (30, 'Setting up add-ons'),
    'win_rows': (45, 'Loading your first rows'),
    'win_art': (80, 'Loading posters and details'),
}
HERO, ROW = 4000, 5002       # Windows Home: the hero list and the Popular Movies row (home.py)
ROWS_LIMIT, ART_LIMIT = 90, 40


def wait_until(check, monitor, limit, clock=time.monotonic, pause=0.5):
    """True when check() becomes true; False after `limit` seconds or when Kodi is closing. A failing check counts as not yet."""
    end = clock() + limit
    while not monitor.abortRequested():
        try:
            if check():return True
        except Exception:
            pass
        if clock() >= end or monitor.waitForAbort(pause):break
    return False


def items(xbmc, control):
    try:return int(xbmc.getInfoLabel('Container(%d).NumItems' % control) or 0) > 0
    except ValueError:return False


def start(xbmc, xbmcgui, root, skin, log):
    """The running screen on a first open (the shared Startup.xml set Portrait.FirstCover), else None."""
    if not xbmc.getCondVisibility('Skin.HasSetting(Portrait.FirstCover)'):return None
    import sys
    shared = root / 'addons/service.kodi.ios.bootstrap'
    sys.path.insert(0, str(shared / 'resources/lib'))
    import getting_ready, tool_windows
    getting_ready.STAGES.update(STAGES)       # this process only: the phone's table is never edited
    def open_ready(name):
        class Ready(xbmcgui.WindowXMLDialog):
            def onAction(self, action):pass     # no back/close while set-up runs
        shown = tool_windows.build(Ready, name);shown.show();return shown
    def ready():
        return xbmc.getSkinDir() == skin and bool(xbmc.getInfoLabel('System.CurrentWindow')) and not xbmc.getCondVisibility('Window.IsActive(fullscreenvideo)')
    screen = getting_ready.Screen(xbmc, xbmcgui, open_ready, ready, log)
    screen.start(False)
    return screen


def stage(screen, name, log):
    log('Kodi Windows startup: ' + name)
    if screen is not None:screen.set_stage(name)


def load_rows(xbmc, monitor, screen, log):
    """Stages 3 and 4: wait for the hero row, then for the first poster row. Returns what was reached, for the log."""
    stage(screen, 'win_rows', log)
    first = wait_until(lambda: items(xbmc, HERO), monitor, ROWS_LIMIT)
    stage(screen, 'win_art', log)
    second = wait_until(lambda: items(xbmc, ROW), monitor, ART_LIMIT) if first else False
    return {'hero': first, 'row': second}


def finish(screen, log):
    if screen is None:return
    try:screen.set_stage('complete')
    except Exception:pass
    screen.finish()
