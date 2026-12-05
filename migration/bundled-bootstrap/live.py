"""RunScript(service.kodi.ios.bootstrap,live[,sports]): the Live page (live_page.py draws it; owner-approved mockup boards 5, 7, 9 and 10; DEC-082).
`live` is the whole Live tab (sports channels left out); `live sports` is Library > Sports > Live channels (only the sports channels, as one list).
The page opens at once, reads the playlist in a thread (from the cache while it is fresh), and a tap on a channel opens a sheet: Watch live, Favourite, Hide."""
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
import live_page as lp  # noqa: E402
import live_tv as lt  # noqa: E402

BACK_KEYS = (9, 10, 92, 110)
ERROR = {'state': 'error', 'sub': 'Not updated', 'err.title': 'Can’t load your playlist', 'err.text': 'The playlist link did not answer. Check the link, then try again.'}
NONE = {'state': 'none', 'sub': '', 'none.title': 'No playlist yet', 'none.text': 'Add a playlist in Settings › Accounts to watch live channels.'}
WAIT_PLAY = 30   # seconds a channel gets to start before the app says it is not working (ABC News Live took 12-14 s to open on the phone)


def tz_offset():
    return -time.timezone if not time.localtime().tm_isdst else -time.altzone


def items(cards, xbmcgui):
    out = []
    for c in cards:
        item = xbmcgui.ListItem(c['label'], c['show'])
        item.setArt({'thumb': c['logo'], 'icon': c['logo']})
        for key in ('tint', 'initials', 'bar', 'fav', 'times', 'url', 'key', 'plot', 'poster', 'meta'):
            item.setProperty(key, c.get(key, ''))
        out.append(item)
    return out


def play(card, profile, xbmc, xbmcgui, notify, note):
    """Start a channel (the Live page is closed by the caller first: Sports does the same, because a modal page left open sits over the video
    while it opens and again when it ends; owner log ed915187, 2026-12-05). Returns what watch() needs."""
    item = xbmcgui.ListItem(card['label'], path=card['url'])
    item.setArt({'thumb': card['logo']})
    item.setInfo('video', {'title': card['label']})
    xbmc.Player().play(card['url'], item)
    return card


def watch(card, profile, xbmc, notify):
    """When the channel has not started after WAIT_PLAY seconds it counts as failed (a few failures hide it) and the person is told."""
    monitor = xbmc.Monitor()
    start = time.time()
    while time.time() - start < WAIT_PLAY:
        if monitor.waitForAbort(1):
            return
        if xbmc.Player().isPlayingVideo():
            lt.mark_played(profile, {'id': card['key'], 'url': card['url']})
            return
    xbmc.Player().stop()
    lt.mark_failed(profile, {'id': card['key'], 'url': card['url']})
    notify('This channel isn’t working right now.')


def run(args):
    import xbmc
    import xbmcgui
    import xbmcvfs
    profile = xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap/')
    mode = args[0] if args else ''

    def notify(text):
        xbmcgui.Dialog().notification('Live', text, xbmcgui.NOTIFICATION_INFO, 4000, False)

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            self.data = {}
            self.stop = threading.Event()
            self.setProperty('title', 'Live channels' if mode == 'sports' else 'Live')
            self.setProperty('sub', 'Loading')
            self.load()

        def show(self, props):
            for key, value in props.items():
                if self.getProperty(key) != value:
                    self.setProperty(key, value)

        def load(self):
            def work():
                # Two passes: the channels draw at once with whatever guide is already saved, then the guide is fetched (it can be 4-5 MB) and the page is drawn again if it
                # changed. A slow guide never keeps the page on "Loading".
                guided = any(pl.get('guide') for pl in lt.playlists(profile))
                before = None
                for network in ((False, True) if guided else (True,)):
                    try:
                        if mode == 'sports':
                            data = lt.sports_page(profile, now=time.time(), tz_offset=tz_offset(), network=network)
                        else:
                            data = lt.page(profile, now=time.time(), tz_offset=tz_offset(), details=lt.tmdb_details(profile), network=network)
                            self.ask_tmdb(data.get('hints', []))
                    except Exception as error:
                        xbmc.log('Kodi iOS live: could not load (%s)' % type(error).__name__, xbmc.LOGWARNING)
                        data = {'state': 'error', 'rows': [], 'chips': [], 'name': 'your playlist'}
                    if self.stop.is_set():
                        return
                    if network and before is not None and data == before:
                        return               # the guide changed nothing: the page is already right
                    before = data
                    self.draw(data)
                    if data.get('state') == 'error':
                        return
            threading.Thread(target=work, daemon=True).start()

        def draw(self, data):
            if self.stop.is_set():
                return
            self.data = data
            state = data['state']
            if state == 'error':
                props = dict(ERROR)
                props['err.title'] = 'Can’t load %s' % data.get('name', 'your playlist')
                return self.show(props)
            if state == 'none' and mode != 'sports':
                return self.show(NONE)
            if mode == 'sports':
                self.show({'state': 'ok' if data['cards'] else 'none', 'sub': '%s · {:,} sports channels'.format(data['count']) % data['name'], 'all': '1', 'solo': 'true', 'all.title': 'Sports channels',
                           'none.title': 'No sports channels', 'none.text': 'Your playlist has no sports channels right now.'})
                self.fill_all(data['cards'])
                return
            props = {'state': 'ok', 'sub': '%s · {:,} channels'.format(data['count']) % data['name'], 'chip': '', 'all': ''}
            for n in range(5):
                props['chip.%d' % n] = data['chips'][n] if n < len(data['chips']) else ''
                props['chip.%d.on' % n] = 'true' if n == 0 else ''
            for r in range(1, lp.ROWS + 1):
                if r <= len(data['rows']):
                    title, cards, total, _full = data['rows'][r - 1]
                    props['row.%d.title' % r] = title
                    self.fill(lp.LIST0 + r, cards)
                else:
                    props['row.%d.title' % r] = ''
            self.show(props)

        def ask_tmdb(self, hints):
            """Details for the films and episodes now on: asked from a thread (TMDb Helper), kept, and the page redrawn once when there is something new."""
            if not hints or getattr(self, 'asking', False):
                return
            self.asking = True

            def work():
                import json
                import live_tmdb

                def rpc(directory):
                    reply = json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'Files.GetDirectory', 'params': {'directory': directory, 'media': 'video',
                                      'properties': ['title', 'year', 'rating', 'plot', 'art', 'runtime', 'genre', 'premiered'], 'limits': {'start': 0, 'end': 5}}})))
                    return (reply.get('result') or {}).get('files') or []
                try:
                    asked = live_tmdb.fill(profile, hints, rpc)
                except Exception as error:
                    xbmc.log('Kodi iOS live: TMDb details (%s)' % type(error).__name__, xbmc.LOGWARNING)
                    asked = 0
                self.asking = False
                if asked and not self.stop.is_set():
                    self.load()
            threading.Thread(target=work, daemon=True).start()

        def fill(self, control_id, cards):
            ctl = self.getControl(control_id)
            ctl.reset()
            ctl.addItems(items(cards, xbmcgui))

        def fill_all(self, cards):
            self.fill(lp.ALL, cards)

        def card_at(self, control_id):
            item = self.getControl(control_id).getSelectedItem()
            if item is None:
                return None
            return {'label': item.getLabel(), 'show': item.getLabel2(), 'logo': item.getArt('thumb'), 'url': item.getProperty('url'), 'key': item.getProperty('key'),
                    'fav': item.getProperty('fav'), 'times': item.getProperty('times'), 'plot': item.getProperty('plot'), 'poster': item.getProperty('poster'), 'meta': item.getProperty('meta')}

        def sheet(self, card):
            import choice_sheet
            fav = bool(card['fav'])
            spec = {'heading': card['label'], 'sub': ' · '.join(x for x in (card['meta'] or card['show'], card['times']) if x) or 'Live',
                    'chip': 'LIVE', 'chip_kind': 'live', 'tile_art': card.get('logo') or '',
                    'rows': [{'label': 'Watch live', 'primary': True},
                             {'label': 'Remove from favourites' if fav else 'Add to favourites', 'tint': 'FF3A3A3C', 'glyph': 'star.png', 'plain': True},
                             {'label': 'Hide this channel', 'danger': True, 'tint': 'FF4A2523', 'glyph': 'eye-slash.png'}]}
            if card.get('plot'):
                spec['foot'] = card['plot'] + '\nDetails from TMDb'
            choice = choice_sheet.choose(spec)
            channel = {'id': card['key'], 'url': card['url']}
            if choice == 0:
                self.started = play(card, profile, xbmc, xbmcgui, notify, None)
                self.finish()
                xbmc.executebuiltin('Dialog.Close(all,true)')
            elif choice == 1:
                lt.toggle(profile, 'fav', channel)
                self.load()
            elif choice == 2:
                lt.toggle(profile, 'hidden', channel)
                self.load()

        def onAction(self, action):
            if action.getId() in BACK_KEYS:
                if self.getProperty('all') and mode != 'sports':
                    self.setProperty('all', '')
                else:
                    self.finish()

        def onClick(self, control):
            if control == lp.BACK:
                if self.getProperty('all') and mode != 'sports':
                    self.setProperty('all', '')
                else:
                    self.finish()
            elif control == lp.RETRY:
                self.setProperty('sub', 'Loading')
                self.load()
            elif control == lp.CHECK:
                xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,accounts_page)')
            elif control == lp.ADD:
                xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,accounts_page)')
            elif control == lp.MORE0:
                self.setProperty('all', '')
            elif lp.MORE0 < control <= lp.MORE0 + lp.ROWS:
                r = control - lp.MORE0
                if r <= len(self.data.get('rows', [])):
                    title, _cards, _total, full = self.data['rows'][r - 1]
                    self.setProperty('all.title', title)
                    self.fill_all(full)
                    self.setProperty('all', str(r))
            elif 9200 <= control < 9205:
                n = control - 9200
                for k in range(5):
                    self.setProperty('chip.%d.on' % k, 'true' if k == n else '')
                self.setProperty('chip', '' if n == 0 else str(n))
            elif lp.LIST0 < control <= lp.LIST0 + lp.ROWS or control == lp.ALL:
                card = self.card_at(control)
                if card:
                    self.sheet(card)

        def finish(self):
            self.stop.set()
            self.close()

    try:
        page = Page(lp.WINDOW, HERE, 'Default', '1080i')
    except RuntimeError:
        xbmcvfs.listdir(os.path.join(xbmcvfs.translatePath('special://skin/'), 'portrait') + '/')
        page = Page(lp.WINDOW, HERE, 'Default', '1080i')
    page.doModal()
    if hasattr(page, 'stop'):
        page.stop.set()
    started = getattr(page, 'started', None)
    del page
    if started:
        watch(started, profile, xbmc, notify)


if __name__ == '__main__':
    run(sys.argv[1:])
