"""Windows only: the Movies and TV pages' pictures go into Kodi's picture cache in the background, once Home has settled (owner 2026-12-18, fresh build:
"tv rows and movie rows are slow to load but home page is perfect apon startup").

Home is quick on a first start because the start-up screen waits for its hero and first rows. The Movies and TV pages have no such wait: tab_rows.py loads their
row lists in the background (the lists come from saved copies in under half a second), but every picture is still downloaded the first time the page is shown.
This reads the pictures those rows will draw (the skin's own choice per row: landscape, else fanart, else poster for the wide rows; the poster for the poster
rows; fanart for the hero) and opens each as image://<address>/ through Kodi's file layer. Kodi's image file opens a picture by putting it in the picture cache
first (CImageFile::Open: CheckCachedImage, else CacheImage), so the page later draws it from disk.

It never stands in front of anything: it starts only after Home has been quiet for QUIET seconds, takes one picture at a time with a pause between, stops while
a video plays, a dialog is open or Home is not on top, and stops for good at CAP pictures. Compatible with Kodi's embedded Python 3.8."""
import re
import time
from urllib.parse import quote

TABS = (('movies', 14000, tuple(range(15001, 15013))), ('tv', 24000, tuple(range(25001, 25013))))
PER_ROW = 10        # the posters one screen shows, plus a few
HEROES = 5          # the hero turns through its first items
CAP = 240           # pictures a session warms at most
QUIET = 4.0         # seconds Home has been on top and still before the first picture
PAUSE = 0.15        # seconds between pictures: a low-priority trickle, never a burst
POLL = 1.0
SEEN = 'Window(Home).Property(Portrait.Seen.%s)'


def row_kinds(home_xml):
    """{list id: 'wide' | 'poster'} from the skin's Home.xml: a row whose item layout draws ListItem.Art(landscape) is wide (landscape, else fanart, else
    poster, as the layout's own visible conditions choose); one that draws only the poster is a poster row."""
    kinds = {}
    for match in re.finditer(r'<control type="(?:list|panel|fixedlist|wraplist)" id="(\d+)"', home_xml):
        start = match.end()
        end = home_xml.find('<focusedlayout', start)
        layout = home_xml[start:end if end > 0 else start + 4000]
        if 'ListItem.Art(landscape)' in layout:
            kinds[int(match.group(1))] = 'wide'
        elif 'ListItem.Art(poster)' in layout:
            kinds[int(match.group(1))] = 'poster'
    return kinds


def pick(art, kind):
    """The address the row will draw, or ''."""
    if kind == 'hero':
        return art.get('fanart', '')
    if kind == 'wide':
        return art.get('landscape') or art.get('fanart') or art.get('poster') or ''
    return art.get('poster', '')


def cache_path(url):
    """Kodi's image:// form of an address: opening it puts the picture in the picture cache."""
    return 'image://%s/' % quote(url, safe='')


def quiet(xbmc):
    return bool(xbmc.getCondVisibility('Window.IsActive(home) + !Player.HasVideo + !System.HasActiveModalDialog'))


def wanted(xbmc, kinds, per_row=PER_ROW, heroes=HEROES):
    """[(tab, address)] for every tab whose rows have loaded (its Seen mark is set and no row is still updating), in the order the page shows them."""
    out = []
    for tab, hero, rows in TABS:
        if xbmc.getInfoLabel(SEEN % tab) != '1':
            continue
        lists = [(hero, 'hero', heroes)] + [(ident, kinds[ident], per_row) for ident in rows if ident in kinds]
        if any(xbmc.getCondVisibility('Container(%d).IsUpdating' % ident) for ident, _, _ in lists):
            continue
        for ident, kind, limit in lists:
            try:count = int(xbmc.getInfoLabel('Container(%d).NumItems' % ident) or 0)
            except ValueError:count = 0
            for index in range(min(count, limit)):
                item = 'Container(%d).ListItemAbsolute(%d).Art(%%s)' % (ident, index)
                art = {name: xbmc.getInfoLabel(item % name) for name in ('landscape', 'fanart', 'poster')}
                url = pick(art, kind)
                if url.startswith(('http://', 'https://')):
                    out.append((tab, url))
    return out


def warm(open_file, url):
    """Open the picture through Kodi's image file once (that caches it); False when Kodi could not."""
    try:
        handle = open_file(cache_path(url))
        handle.close()
        return True
    except Exception:
        return False


def run(xbmc, xbmcvfs, monitor, home_xml_path, log, clock=time.monotonic):
    try:
        with open(home_xml_path, encoding='utf-8') as source:
            kinds = row_kinds(source.read())
    except OSError:
        log('Kodi Windows tab pictures: Home.xml not readable, nothing warmed')
        return
    done, counts, began, logged, quiet_since = set(), {}, {}, set(), None
    while not monitor.abortRequested() and len(done) < CAP:
        if not quiet(xbmc):
            quiet_since = None
        else:
            quiet_since = quiet_since or clock()
            if clock() - quiet_since >= QUIET:
                todo = [(tab, url) for tab, url in wanted(xbmc, kinds) if url not in done]
                for tab, url in todo:
                    if monitor.abortRequested() or not quiet(xbmc) or len(done) >= CAP:
                        break
                    began.setdefault(tab, clock())
                    done.add(url)
                    if warm(xbmcvfs.File, url):
                        counts[tab] = counts.get(tab, 0) + 1
                    if monitor.waitForAbort(PAUSE):
                        return
                else:   # every picture asked for so far is done: say so once per page
                    for tab in sorted(set(began) - logged):
                        logged.add(tab)
                        log('Kodi Windows tab pictures: %s, %d pictures in the picture cache in %.1f s' % (tab, counts.get(tab, 0), clock() - began[tab]))
        if monitor.waitForAbort(POLL):
            return
    if len(done) >= CAP:
        log('Kodi Windows tab pictures: stopped at %d pictures' % CAP)
