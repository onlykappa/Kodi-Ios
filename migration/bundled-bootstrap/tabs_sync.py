"""RunScript(service.kodi.ios.bootstrap,tabs_sync): brings the skin tab bar in line with Settings › Tabs and the Live playlist.

Reads which tabs are switched off (skin settings Portrait.TabOff.<tab>) and whether Live has anything to show (a playlist or the free channels), then writes the settings the skin bar draws from
(ios_tabs.sync: Portrait.HasLive, Portrait.TabCount) and the playlist name Settings › Tabs shows under Live. Runs after a Tabs switch, after a playlist is
added or removed, and when Accounts opens."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'lib'))


def run(argv=()):
    import xbmc
    import xbmcgui
    import xbmcvfs
    import ios_tabs
    import live_tv
    profile = xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap/')
    lists = live_tv.playlists(profile)
    sources = live_tv.sources(profile)      # the person's playlists and the free channels (DEC-104): Live has something to show without a playlist (owner, 2026-12-09: no Live switch in Tabs)
    off = {k for k in ios_tabs.SWITCHABLE if xbmc.getCondVisibility('Skin.HasSetting(%s%s)' % (ios_tabs.OFF, k))}
    ios_tabs.sync(bool(sources), off, xbmc.executebuiltin)
    xbmcgui.Window(10000).setProperty('KodiIOS.LiveName', (lists[0].get('name') or 'My IPTV') if lists else 'Free channels' if sources else '')


if __name__ == '__main__':
    run(sys.argv[1:])
