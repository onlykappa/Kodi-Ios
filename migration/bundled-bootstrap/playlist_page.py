"""RunScript(service.kodi.ios.bootstrap,playlist_page[,manage,N]): add, open or remove a Live playlist (Accounts › Your sources; mockup board 4 of streaming-sections-mockups.html).
Add asks for a name, the playlist link and an optional guide link with the iPhone keyboard, checks the link, and saves it only when it is a channel list (live_tv.add).
Manage (a tap on a saved playlist) offers Open Live and Remove playlist. The links stay in the profile (live_tv.json, owner-only); they are never logged."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'lib'))


def run(argv=()):
    import xbmc
    import xbmcgui
    import xbmcvfs
    import choice_sheet
    import live_tv
    profile = xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap/')
    here = os.path.dirname(os.path.abspath(__file__))
    dialog = xbmcgui.Dialog()
    if argv and argv[0] == 'manage':
        lists = live_tv.playlists(profile)
        n = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 0
        if n >= len(lists):
            return
        pl = lists[n]
        spec = {'heading': pl.get('name') or 'My IPTV', 'sub': '{:,} channels'.format(int(pl.get('channels') or 0)),
                'rows': [{'label': 'Open Live', 'detail': ''}, {'label': 'Remove playlist', 'detail': 'Your channels and favourites from it are forgotten.'}]}
        choice = choice_sheet.choose(spec, xbmcgui=xbmcgui, xbmc=xbmc, path=here)
        if choice == 0:
            xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,live)')
        elif choice == 1:
            live_tv.remove(profile, pl['url'])
            xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,tabs_sync)')
        return
    # One sheet with the three fields and an Add action (mockup board 4): a field row opens the iPhone keyboard and shows what was typed.
    fields = {'name': 'My IPTV', 'url': '', 'guide': ''}
    error = ''
    while True:
        shown = lambda v: (v if len(v) < 34 else v[:31] + '…') if v else 'Not set'
        spec = {'heading': 'Add a playlist', 'sub': error or 'Paste the link to an M3U playlist.',
                'rows': [{'label': 'Name', 'detail': shown(fields['name'])},
                         {'label': 'Playlist link', 'detail': shown(fields['url'])},
                         {'label': 'Guide link (optional)', 'detail': shown(fields['guide'])},
                         {'label': 'Add playlist', 'detail': 'Checks the link first.'}]}
        choice = choice_sheet.choose(spec, xbmcgui=xbmcgui, xbmc=xbmc, path=here)
        if choice < 0:
            return
        if choice == 0:
            fields['name'] = dialog.input('Name', defaultt=fields['name']) or fields['name']
        elif choice in (1, 2):
            key = 'url' if choice == 1 else 'guide'
            fields[key] = dialog.input('Playlist link (https://…)' if choice == 1 else 'Guide link (optional)', defaultt=fields[key], type=xbmcgui.INPUT_ALPHANUM)
        else:
            if not fields['url']:
                error = 'Add the playlist link first.'
                continue
            dialog.notification('Live', 'Checking the link…', xbmcgui.NOTIFICATION_INFO, 2500, False)
            ok, *info = live_tv.check(fields['url'])
            if not ok:
                error = info[0]
                continue
            ok, info = live_tv.add(profile, fields['name'], fields['url'], fields['guide'])
            if ok:
                xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,tabs_sync)')
                dialog.notification('Live', '{} added · {:,} channels'.format(fields['name'], info[0]), xbmcgui.NOTIFICATION_INFO, 4000, False)
                return
            error = str(info)


if __name__ == '__main__':
    run(sys.argv[1:])
