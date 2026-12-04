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
    name = dialog.input('Name', defaultt='My IPTV')
    if not name:
        return
    url = ''
    while True:
        url = dialog.input('Playlist link (https://…)', defaultt=url, type=xbmcgui.INPUT_ALPHANUM)
        if not url:
            return
        dialog.notification('Live', 'Checking the link…', xbmcgui.NOTIFICATION_INFO, 2500, False)
        ok, *info = live_tv.check(url)
        if ok:
            break
        if not dialog.yesno('Can’t add this playlist', info[0], nolabel='Cancel', yeslabel='Try again'):
            return
    guide = dialog.input('Guide link (optional)', type=xbmcgui.INPUT_ALPHANUM)
    ok, info = live_tv.add(profile, name, url, guide)
    if ok:
        xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,tabs_sync)')
        dialog.notification('Live', '%s added · {:,} channels'.format(info[0]) % name, xbmcgui.NOTIFICATION_INFO, 4000, False)


if __name__ == '__main__':
    run(sys.argv[1:])
