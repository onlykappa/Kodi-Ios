"""PC #119: a show page took 15-32 s to show its episodes (TMDb Helper builds the season folder: 19.7 s for a 200-episode season, about 5 s for a short one).

TMDb Helper caches what it builds, so a second open is quick. This warms that cache in the background for the shows on the Home rows: for each, one at a time, it asks the seasons
folder and then the first season's folder through JSON-RPC (the same folders the show page opens), never while a video plays and never more than LIMIT shows per pass. A show is asked
at most once every TTL. Counts and seconds only are logged. Compatible with Kodi's embedded Python 3.8.
"""
import json
import os
import time

WAIT_FOR_PAGE = 300
MARKER = 'addon_data/service.kodi.windows.bootstrap/show-warm.json'
TTL = 6 * 3600
LIMIT = 12              # shows per pass
PER_ROW = 4             # first items of each row
SEASONS = 'plugin://plugin.video.themoviedb.helper/?info=seasons&tmdb_type=tv&tmdb_id=%s'


def shows(rows, per_row=PER_ROW, limit=LIMIT):
    """TMDb ids of the shows in the first items of each row (cached list copies), in order, no duplicates."""
    found = []
    for items in rows or []:
        for item in (items or [])[:per_row]:
            if not isinstance(item, dict):
                continue
            info = item.get('info') or {}
            tmdb = str((item.get('ids') or {}).get('tmdb') or (item.get('props') or {}).get('tmdb_id') or '')
            if info.get('mediatype') == 'tvshow' and tmdb.isdigit() and tmdb not in found:
                found.append(tmdb)
    return found[:limit]


def first_season(files):
    """The folder of the first real season (season 1, else the lowest above 0) in a seasons listing, or ''."""
    best = None
    for entry in files or []:
        try:
            number = int(entry.get('season') if entry.get('season') is not None else -1)
        except (TypeError, ValueError):
            continue
        if number > 0 and entry.get('file') and (best is None or number < best[0]):
            best = (number, entry['file'])
    return best[1] if best else ''


def run(ids, profile, rpc, wait, busy, now=time.time, pause=4.0, log=lambda text: None):
    """Warm each id not asked in the last TTL. rpc(path) returns the files of a folder. Returns the number warmed."""
    path = os.path.join(profile, MARKER)
    try:
        with open(path, encoding='utf-8') as f:
            asked = json.load(f)
        asked = {k: v for k, v in asked.items() if isinstance(v, (int, float)) and now() - v < TTL} if isinstance(asked, dict) else {}
    except (OSError, ValueError):
        asked = {}
    count, episodes, asked_for = 0, 0, 0
    began_all = now()
    for tmdb in ids:
        asked_for += 1
        if tmdb in asked:
            continue
        gave_up = False
        for _ in range(int(WAIT_FOR_PAGE / 5)):   # PC #134: a sports page opened in the middle of a warm pass took 11 s; a page, a dialog or a video is open: wait, then go on
            if not busy():
                break
            if wait(5):
                return count
        else:
            gave_up = True
        if gave_up:
            break
        began = now()
        try:
            season = first_season(rpc(SEASONS % tmdb))
            seen = len(rpc(season) or []) if season and not busy() else 0
        except Exception as error:      # one show failing never stops the rest
            log('show warm: one show failed (%s)' % type(error).__name__)
            seen = 0
        asked[tmdb] = now()
        count += 1
        episodes += seen
        log('show warm: seasons and season 1 (%d episodes) ready in %.1f s' % (seen, now() - began))
        if wait(pause):
            break
    if count:
        log('Kodi Windows show warm pass: %d of %d shows, %d episodes, %.1f s' % (count, len(list(ids)) if hasattr(ids, '__len__') else asked_for, episodes, now() - began_all))
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(asked, f)
        except OSError:
            pass
    return count


def watch_stop(xbmc, monitor, base, forget, log):
    """When a video stops, the saved episode listings are dropped (watched marks and resume points change). Runs for the life of Kodi on its own thread. Never raises."""
    playing = False
    while not monitor.waitForAbort(2.0):
        try:
            now = bool(xbmc.getCondVisibility('Player.HasVideo'))
            if playing and not now:
                gone = forget(base)
                if gone:
                    log('Kodi Windows show listings: %d saved episode lists dropped after playback' % gone)
            playing = now
        except Exception:
            pass


def focused_show(xbmc):
    """TMDb id of the show under the cursor ('' when the focused item is not a show with a TMDb id)."""
    if xbmc.getInfoLabel('ListItem.DBType') != 'tvshow':
        return ''
    tmdb = xbmc.getInfoLabel('ListItem.Property(tmdb_id)') or xbmc.getInfoLabel('ListItem.UniqueID(tmdb)')
    return tmdb if tmdb.isdigit() else ''


def focus_warm(xbmc, monitor, profile, rpc, log, dwell=0.7, clock=time.monotonic):
    """WIN-155: a show reached from search or any page other than Home's rows was never warmed, so its page took 13 s (8 s wait + the 5 s season folder).
    The cursor resting on a show for `dwell` seconds warms its seasons and first season now (the same folders the page opens; TMDb Helper keeps what it builds),
    so the click that follows draws from the saved listing. One show at a time, never while a video plays or a dialog is up. Runs for the life of Kodi. Never raises."""
    current, since = '', 0.0
    while not monitor.waitForAbort(0.25):
        try:
            tmdb = '' if xbmc.getCondVisibility('Player.HasVideo | System.HasActiveModalDialog') else focused_show(xbmc)
            if tmdb != current:
                current, since = tmdb, clock()
                continue
            if tmdb and clock() - since >= dwell:
                began = clock()
                if run([tmdb], str(profile), rpc, monitor.waitForAbort, lambda: bool(xbmc.getCondVisibility('Player.HasVideo | System.HasActiveModalDialog')), pause=0.1,
                       log=lambda text: log('Kodi Windows ' + text)):
                    log('Kodi Windows show warm: focused show warmed %.1f s after the cursor stopped on it' % (clock() - since))
                current = ''   # asked (run() keeps its own once-per-TTL list): wait for the cursor to move to another show
        except Exception as error:
            log('Kodi Windows show warm: focus watcher %s' % type(error).__name__)
