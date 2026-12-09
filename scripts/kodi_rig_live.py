"""Rig-only page: Sports > Live Now drawn from fixed games (no network), for the side-by-side with the approved mockup.

kodi_rig.py copies this into the running rig's bootstrap add-on as rig_live.py and writes live_fixture.json beside it (the games, with stand-in crest files).
Run inside Kodi: RunScript(service.kodi.ios.bootstrap, rig_live, four|hard|none). Evidence class: desktop Kodi rig; the crests are drawn stand-ins."""
import json
import os
import sys
import time

import xbmcgui
import xbmcvfs

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
sys.path.insert(0, HERE)


def run(args=()):
    import sports_live
    import sports_live_page as lp
    fixture = json.load(open(os.path.join(HERE, 'live_fixture.json')))
    name = args[0] if args else 'four'
    now = int(time.time())
    day = (now // 86400 + 1) * 86400   # tomorrow 00:00 UTC; the page runs on UTC here (offset 0)
    soon = [dict(game, start=day + game.pop('hour') * 3600) for game in (dict(g) for g in fixture.get('soon', []))] if name == 'none' else []
    props, _ = sports_live.props_for(fixture.get(name, []), 'All', soon, now, 0, now)

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            lp.fill_bars(self, props)

    page = Page(lp.WINDOW, HERE, 'Default', '1080i')
    for key, value in props.items():
        page.setProperty(key, value)
    page.doModal()


if __name__ == '__main__':
    run(sys.argv[1:])
