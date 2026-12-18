"""Size the desktop episode block to its loaded rows, without blocking loading."""

ROW_HEIGHT = 232
WRAP = 9560      # the group round list 60 (ui/show.py): the page's grouplist spaces its children by this group's height, so it is sized with the list
TALL_LIST = 928   # the page's own list height (ui/show.py): four rows, so the whole list fits in the window and Kodi shows its first rows when the list takes focus; longer seasons scroll inside the list


def fit_once(xbmc, window, previous, log):
    """Resize the settled episode block on both a show and a season page."""
    if not xbmc.getCondVisibility('Window.IsActive(videos) + [Container.Content(seasons) | Container.Content(episodes)]'):
        return None
    ident = 60 if xbmc.getCondVisibility('Container.Content(seasons)') else 52
    if not xbmc.getCondVisibility('Control.IsVisible(%d) + !Container(%d).IsUpdating' % (ident, ident)):
        return previous
    try:
        count = int(xbmc.getInfoLabel('Container(%d).NumItems' % ident) or 0)
    except ValueError:
        return previous
    if count <= 0:
        return previous  # A short empty viewport must not interfere with its provider's first load.
    key = (ident, xbmc.getInfoLabel('Container(%d).FolderPath' % ident), count)
    if key == previous:
        return previous
    # Keep the Window proxy alive until after the control call. Dropping a
    # temporary Window immediately after getControl invalidates its wrappers.
    owner = window()
    control = owner.getControl(ident)
    height = min(count * ROW_HEIGHT, TALL_LIST)
    control.setHeight(height)
    if ident == 60:
        owner.getControl(WRAP).setHeight(height)
    log('Kodi Windows episode fit: %d rows, %d px' % (count, height))
    return key


def run(xbmc, monitor, log):
    import xbmcgui
    previous = None
    while not monitor.waitForAbort(0.5):
        try:
            previous = fit_once(xbmc, lambda: xbmcgui.Window(10025), previous, log)
        except Exception as error:
            log('Kodi Windows episode fit: %s' % type(error).__name__)
            monitor.waitForAbort(2)
