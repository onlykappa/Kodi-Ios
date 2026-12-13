"""Customisation and Streaming pages of the Windows Settings (IOSWinCustom.xml, IOSWinTabs.xml, IOSWinStreaming.xml, IOSWinBadges.xml, IOSWinInfo.xml, IOSWinControls.xml, IOSWinViews.xml, drawn by
migration/windows/ui/customise.py). Compatible with Kodi's embedded Python 3.8.

The rows are the phone's own (settings_page.py lists: the same skin settings and names), so a choice made here is the choice the phone makes. Row kinds:
  switch  a skin setting that is on or off (some are stored inverted); a click runs Skin.ToggleSetting and the row's follow-up (the Tabs rows run tabs_sync so the tab bar follows)
  radio   one of several ways to show something (View types): a click runs the row's builtins, a tick shows the one that is set
  action  runs the phone's builtins (Hide controls after, the rows of a tab); the value on the right is read from the skin
  open    opens another of these pages (the Customisation list), or a Kodi window / script
Window property cu.N is the state of row N: '1' on or ticked, otherwise '0' (action rows: the value text).
"""
import sys

FIRST_ROW = 9920
CLOSE = 9900
PAGES = {'custom': ('Customisation', 'IOSWinCustom.xml'), 'tabs': ('Tabs', 'IOSWinTabs.xml'), 'streaming': ('Streaming', 'IOSWinStreaming.xml'), 'badges': ('Poster badges', 'IOSWinBadges.xml'),
         'info': ('Info page', 'IOSWinInfo.xml'), 'controls': ('Video controls', 'IOSWinControls.xml'), 'views': ('View types', 'IOSWinViews.xml')}
HUB = [('Home screen', [('Tabs', 'tabs')]), ('Pages', [('Video controls', 'controls'), ('Info page', 'info'), ('View types', 'views'), ('Poster badges', 'badges')]),
       ('More', [('Skin settings', 'RunScript(service.kodi.ios.bootstrap,skin_settings_page)'), ('TMDb Helper', 'Addon.OpenSettings(plugin.video.themoviedb.helper)')])]


def _builtins(actions):
    return [a for a in str(actions).split('\x00') if a and not a.startswith(('SetProperty(', 'SetFocus('))]


def groups(kind, lib=None):
    """[(caption, [row dict, ...]), ...] for a page, in the phone's order."""
    if lib and lib not in sys.path:
        sys.path.insert(0, lib)
    if kind == 'custom':
        return [(caption, [{'kind': 'open', 'text': text, 'target': target} for text, target in rows]) for caption, rows in HUB]
    import settings_page as sp
    source = {'tabs': sp.tab_page(True), 'streaming': sp.STREAM, 'badges': sp.BADGES, 'info': sp.INFO, 'controls': sp.OSD, 'views': sp.VIEWS}[kind]
    out = []
    for caption, rows, _ in source:
        made = []
        for row in rows:
            if isinstance(row, dict):
                made.append(dict(row, kind='switch'))
            elif row[0] == 'radio':
                made.append({'kind': 'radio', 'text': row[1][1], 'actions': _builtins(row[1][2]), 'cond': row[2]})
            elif row[0] == 'value' and _builtins(row[1][2]):
                made.append({'kind': 'action', 'text': row[1][1], 'actions': _builtins(row[1][2]), 'value': row[1][5]})
        if made:
            out.append((caption, made))
    return out


def flat(kind, lib=None):
    return [r for _, rows in groups(kind, lib) for r in rows]


def info_value(expr, get):
    """The text of an `$INFO[label,prefix,suffix]` value (get(label) reads one skin label); '' when the label is empty."""
    expr = str(expr or '')
    if not expr.startswith('$INFO[') or not expr.endswith(']'):
        return expr
    parts = expr[6:-1].split(',')
    value = get(parts[0])
    if not value:
        return ''
    return (parts[1] if len(parts) > 1 else '') + value + (parts[2] if len(parts) > 2 else '')


def is_on(switch, has):
    """True when the row shows on: `has(setting)` is the skin setting; an inverted setting is on while the skin setting is off."""
    return bool(has(switch['setting'])) != bool(switch.get('inverted'))


def show(kind):
    import time
    import xbmc
    import xbmcgui
    import xbmcaddon
    path = xbmcaddon.Addon('service.kodi.ios.bootstrap').getAddonInfo('path')
    lib = path.rstrip('/\\') + '/resources/lib'
    rows = flat(kind, lib)
    has = lambda setting: xbmc.getCondVisibility('Skin.HasSetting(%s)' % setting)

    class Sheet(xbmcgui.WindowXMLDialog):
        def onInit(self):
            self.draw()
            self.setFocusId(FIRST_ROW)

        def draw(self):
            for n, row in enumerate(rows):
                if row['kind'] == 'switch':
                    value = '1' if is_on(row, has) else '0'
                elif row['kind'] == 'radio':
                    value = '1' if xbmc.getCondVisibility(row['cond']) else '0'
                elif row['kind'] == 'action':
                    value = info_value(row.get('value'), xbmc.getInfoLabel)
                else:
                    value = ''
                self.setProperty('cu.%d' % n, value)

        def onClick(self, control):
            if control == CLOSE:
                self.close()
                return
            n = control - FIRST_ROW
            if not 0 <= n < len(rows):
                return
            row = rows[n]
            if row['kind'] == 'open':
                if row['target'] in PAGES:
                    show(row['target'])
                else:
                    xbmc.executebuiltin(row['target'])
                return
            if row['kind'] == 'switch':
                xbmc.executebuiltin('Skin.ToggleSetting(%s)' % row['setting'])
                if row.get('then'):
                    xbmc.executebuiltin(row['then'])
            else:
                for action in row['actions']:
                    xbmc.executebuiltin(action)
            time.sleep(0.2)
            self.draw()

        def onAction(self, action):
            if action.getId() in (9, 10, 92):
                self.close()

    sheet = Sheet(PAGES[kind][1], path, 'Default', '1080i')
    sheet.doModal()
    del sheet
