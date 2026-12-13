"""The Home key on the Home window: jump to the hero's Play button of the tab being shown (PC #119 T033: the keymap's one fixed target only worked on the Home tab)."""

HEROES = {'': 4001, 'movies': 14001, 'tv': 24001}


def run(xbmc=None):
    if xbmc is None:
        import xbmc
    tab = xbmc.getInfoLabel('Window(Home).Property(Portrait.Tab)') or ''
    xbmc.executebuiltin('SetFocus(%d)' % HEROES.get(tab, 4001))
