"""Rig-only pages: the watch flow of board 1 (docs/design/watch-and-live-now-redesign-mockups.html) drawn from fixed data, for the side-by-side with the mockup.

kodi_rig.py copies this into the running rig's bootstrap add-on as rig_watch.py, with watch_poster.png (a drawn stand-in, not film artwork) beside it.
Run inside Kodi: RunScript(service.kodi.ios.bootstrap, rig_watch, searching|ready|picker|opening|auto). Evidence class: desktop Kodi rig."""
import os
import sys

import xbmcgui

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
sys.path.insert(0, HERE)
GB = 1e9


def run(args=()):
    import stream_quality as q
    import watch_get as w
    state = args[0] if args else 'ready'
    title, sub, poster = 'The Man with the Bag', '2026', os.path.join(HERE, 'watch_poster.png')
    rows = [{'quality': k, 'size': gb * GB, 'torrent_hash': n * 40, 'seeders': 9, 'name': 'Movie.%s' % k, 'site': 'a', 'cache': 'cached', 'provider': 'local'}
            for n, (k, gb) in zip('abcd', (('4k', 5.1), ('1080p', 3.7), ('720p', 4.0), ('sd', 7.4)))]
    cards = q.model(rows)
    if state in ('searching', 'ready'):
        window, props = w.WINDOW, w.props({'title': title, 'sub': sub, 'poster': poster}, 12 if state == 'ready' else None)
    else:
        auto = state == 'auto'
        props = q.props(cards, title, sub, auto=auto, tapped='4k' if state in ('opening', 'auto') else None, art={'poster': poster})
        window = q.WINDOW

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            for key, value in props.items():
                self.setProperty(key, value)

    try:
        page = Page(window, HERE, 'Default', '1080i')
    except RuntimeError:     # a window written while Kodi runs: its directory cache may not list it yet
        import xbmcvfs
        xbmcvfs.listdir(os.path.join(xbmcvfs.translatePath('special://skin/'), 'portrait') + '/')
        page = Page(window, HERE, 'Default', '1080i')
    page.doModal()


if __name__ == '__main__':
    run(sys.argv[1:])
