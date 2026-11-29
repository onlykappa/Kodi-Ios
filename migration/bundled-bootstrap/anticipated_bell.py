"""The show page's bell (owner-approved mockup docs/design/anticipated-bell-mockups.html, 2026-11-29): one sheet with the show's upcoming episodes and the two switches for this show.
Tap a switch to flip it (saved at once); Done closes. RunScript(service.kodi.ios.bootstrap,anticipated_bell,tmdb=...,title=...). Logic is resources/lib/anticipated.py;
the window is pages.bell_sheet (IOSBellSheet.xml)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
import anticipated as bell

WINDOW = 'IOSBellSheet.xml'
WAITING = 'IOSBellWaiting.xml'
LIST, ALERT, AUTO = 9770, 9771, 9772


def props(title, info, state, rows, wait=None):
    """The window's properties: the show, its line, the two switches ('on'/'off'), and whether there is a list to show.
    `wait` ({'season': n}): a season announced with nothing dated, so the sheet shows the waiting card (waittitle, waitbody) instead of a list."""
    out = {'title': title or 'This show', 'sub': 'Upcoming episodes' if rows or wait else 'No new episodes announced',
           'alert': 'on' if state['alert'] else 'off', 'auto': 'on' if state['auto'] else 'off', 'rows': 'true' if rows else ''}
    if wait:
        out['waittitle'], out['waitbody'] = bell.waiting_texts(wait)
    return out


def run(xbmc=None, xbmcgui=None, xbmcvfs=None, argv=None):
    if xbmc is None:
        import xbmc
        import xbmcgui
        import xbmcvfs
    import episode_watch
    import source_match
    args = dict(a.split('=', 1) for a in (sys.argv[1:] if argv is None else argv) if '=' in a)
    tmdb, title = args.get('tmdb', '').strip(), args.get('title', '').strip()
    profile = xbmcvfs.translatePath('special://profile/')
    info, episodes, wait = None, [], None
    sample = os.environ.get('KODI_IOS_BELL_SAMPLE') or ''   # the rig cannot reach TMDb: a saved answer ({"info": ..., "episodes": [...]}) stands in
    if not sample and os.path.exists(os.path.join(profile, 'bell_sample.json')):
        sample = os.path.join(profile, 'bell_sample.json')
    if sample:
        import json
        with open(sample, encoding='utf-8') as handle:
            saved = json.load(handle)
        info, episodes, wait = saved.get('info'), saved.get('episodes') or [], saved.get('waiting')
    try:
        if sample:
            raise LookupError('sample')
        key = source_match.tmdb_key()
        lookup = bell.Lookup(key) if key and tmdb.isdigit() else None
        info = lookup.upcoming(tmdb) if lookup else None
        episodes = lookup.episodes(tmdb) if lookup and info else []
        wait = lookup.waiting(tmdb) if lookup and not info else None
    except LookupError:
        pass
    except Exception as error:
        xbmc.log('Kodi iOS bell: lookup failed (%s)' % type(error).__name__, xbmc.LOGWARNING)
    if not info and not wait:
        xbmcgui.Dialog().ok('New episodes', 'There is no upcoming episode for this show right now.')
        return None
    if info and not episodes:
        episodes = [info]   # the season's list did not answer: the next episode alone
    rows = bell.sheet_rows(episodes) if info else []
    start = info or {'season': wait['season'], 'episode': 1}   # what following starts from
    home = xbmcgui.Window(10000)

    def toggle(which):
        state = bell.switches(profile, tmdb)
        preference = None
        if which == 'auto' and not state['auto']:
            try:
                preference = episode_watch.library_preference(profile, title)
            except Exception:
                preference = {'quality': '1080p'}
        state = bell.flip(profile, tmdb, title, which, start, preference, waiting=bool(wait and not info))
        if home.getProperty(bell.PROP_TMDB) == tmdb:
            home.setProperty(bell.PROP_ON, 'true' if state['on'] else '')
            home.setProperty(bell.PROP_DOT, 'true' if state['on'] and info else '')   # a waiting season has no red dot
        return state

    class Sheet(xbmcgui.WindowXMLDialog):
        def fill(self, state):
            for k, v in props(title, info, state, rows, wait if not info else None).items():
                self.setProperty(k, v)

        def onInit(self):
            self.fill(bell.switches(profile, tmdb))
            lst = self.getControl(LIST) if rows else None
            if lst is None:
                return self.focus()
            lst.reset()
            items = []
            for r in rows:
                li = xbmcgui.ListItem(r['title'])
                for k in ('day', 'month', 'sub', 'chip', 'soon'):
                    li.setProperty(k, r[k])
                items.append(li)
            lst.addItems(items)
            self.focus()

        def focus(self):
            try:
                self.setFocusId(ALERT)
            except Exception:
                pass

        def onClick(self, control):
            if control in (ALERT, AUTO):
                self.fill(toggle('alert' if control == ALERT else 'auto'))

        def onAction(self, action):
            if action.getId() in (9, 10, 92, 216, 247, 257, 275, 61467, 61448):
                self.close()

    try:
        sheet = Sheet(WAITING if wait and not info else WINDOW, HERE, 'Default', '1080i')
    except RuntimeError:   # a window file made since Kodi loaded the skin: listing the folder makes Kodi pick it up (as the opening card does)
        xbmcvfs.listdir(xbmcvfs.translatePath('special://skin/portrait/'))
        sheet = Sheet(WAITING if wait and not info else WINDOW, HERE, 'Default', '1080i')
    try:
        sheet.doModal()
    finally:
        del sheet
    return rows


if __name__ == '__main__':
    run()
