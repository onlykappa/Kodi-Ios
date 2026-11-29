"""RunScript(service.kodi.ios.bootstrap,addon_settings,<add-on id>): an add-on's settings (TMDb Helper, Trakt, Umbrella, Elementum ...) as our own pages (owner-approved
docs/design/settings-redesign-mockups.html board G). The add-on's page lists its categories as rows (a single category opens at once); a category is the same page as Kodi's settings
categories (rounded groups, one line per row). Changes are kept until Done writes them with Addon.setSetting; Cancel (or Back from the first page) drops them. A setting this page cannot
edit (a path, an action the add-on runs) uses Kodi's own dialog or runs its action. Content comes from the add-on's resources/settings.xml and its strings (addon_settings_catalog.py)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
import addon_settings_catalog as cat
import settings_category as sc

LIST, BACK_BUTTON, CANCEL, DONE = 9310, 9001, 9311, 9312
BACK = sc.BACK


def run(addon_id):
    import xbmc
    import xbmcaddon
    import xbmcgui
    import xbmcvfs
    import choice_sheet
    try:
        addon = xbmcaddon.Addon(addon_id)
    except Exception:
        xbmcgui.Dialog().notification('Settings', 'That add-on is not installed', xbmcgui.NOTIFICATION_INFO, 3000, False)
        return
    base = addon.getAddonInfo('path')
    handle = xbmcvfs.File(os.path.join(base, 'resources', 'settings.xml'))
    try:
        text = handle.read()
    finally:
        handle.close()
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'replace')
    categories = cat.parse(text)
    name = addon.getAddonInfo('name')
    if not categories:
        xbmc.executebuiltin('Addon.OpenSettings(%s)' % addon_id)       # nothing we can show: Kodi's own dialog
        return
    dialog = xbmcgui.Dialog()
    pending = {}

    def localize(label):
        label = str(label or '')
        if label.isdigit():
            number = int(label)
            return (addon.getLocalizedString(number) if number >= 30000 else xbmc.getLocalizedString(number)) or label
        return label

    def get(sid):
        if sid in pending:
            return pending[sid]
        return addon.getSetting(sid)

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            self.setProperty('bar', 'true')
            self.where = None if len(categories) > 1 else 0       # None: the add-on's own page (its categories), else the category's index
            self.single = len(categories) == 1
            self.fill()

        def fill(self, keep=None):
            if self.where is None:
                self.setProperty('title', name)
                self.setProperty('parent', 'Settings')
                self.rows = [{'type': 'row', 'id': '', 'label': localize(c['label']), 'kind': 'category', 'value': cat.category_summary(c, get, localize), 'on': False, 'enabled': True, 'setting': c} for c in categories]
            else:
                category = categories[self.where]
                self.setProperty('title', localize(category['label']) if not self.single else name)
                self.setProperty('parent', 'Settings' if self.single else name)
                self.rows = cat.category_rows(category, localize, get)
            if self.rows and self.rows[0]['type'] != 'title':
                self.rows.insert(0, {'type': 'title', 'label': ''})      # the same room under the large title as Kodi's categories have
                keep = None if keep is None else keep + 1
            items = sc.build_items(xbmcgui, self.rows, spacer=True)
            lst = self.getControl(LIST)
            lst.reset()
            lst.addItems(items)
            index = keep if keep is not None and keep < len(items) else next((i for i, r in enumerate(self.rows) if r['type'] != 'title'), 0)
            lst.selectItem(index)

        def back(self):
            if self.where is not None and not self.single:
                self.where = None
                self.fill()
            else:
                self.cancel()

        def cancel(self):
            if pending and not dialog.yesno(name, 'Leave without saving your changes?', nolabel='Keep editing', yeslabel='Leave'):
                return
            self.close()

        def onAction(self, action):
            if action.getId() in BACK:
                self.back()

        def onClick(self, control):
            if control == BACK_BUTTON:
                self.back()
            elif control == CANCEL:
                self.cancel()
            elif control == DONE:
                self.save()
            elif control == LIST:
                n = self.getControl(LIST).getSelectedPosition()
                if 0 <= n < len(self.rows) and self.rows[n]['type'] == 'row':
                    self.tap(n)

        def save(self):
            for sid, value in pending.items():
                addon.setSetting(sid, value)
            pending.clear()
            self.close()

        def tap(self, n):
            r = self.rows[n]
            s = r['setting']
            kind = r['kind']
            if kind == 'category':
                self.where = categories.index(s)
                self.fill()
                return
            if not r['enabled']:
                dialog.notification(name, 'This setting is off until the one above it is on', xbmcgui.NOTIFICATION_INFO, 2500, False)
                return
            sid = r['id']
            current = get(sid)
            if kind == 'switch':
                pending[sid] = 'false' if str(current).lower() == 'true' else 'true'
            elif kind == 'choice':
                options = s['options']
                spec = {'heading': r['label'], 'sub': '', 'rows': [{'label': localize(label), 'detail': 'Current' if str(value) == str(current) else ''} for label, value in options]}
                pick = choice_sheet.choose(spec, xbmcgui=xbmcgui)
                if not (0 <= pick < len(options)):
                    return
                pending[sid] = str(options[pick][1])
            elif kind == 'number':
                low, high, step = s['range']
                try:
                    now = float(current) if '.' in str(current) else int(current)
                except (TypeError, ValueError):
                    now = low
                pseudo = {'type': 'number' if isinstance(now, float) else 'integer', 'value': now, 'minimum': low, 'maximum': high, 'step': step, 'control': {}}
                value = sc.stepper(xbmcgui, dialog, r, pseudo)
                if value is None:
                    return
                pending[sid] = str(value)
            elif kind == 'text':
                typed = dialog.input(r['label'], str(current or ''), type=xbmcgui.INPUT_ALPHANUM, option=xbmcgui.ALPHANUM_HIDE_INPUT if s.get('secret') else 0)
                if typed is None or (typed == '' and current and not dialog.yesno(r['label'], 'Clear this setting?')):
                    return
                pending[sid] = typed
            elif kind == 'path':
                picked = dialog.browse(0, r['label'], 'files', '', False, False, str(current or ''))
                if not picked:
                    return
                pending[sid] = picked
            elif kind == 'action':
                action = s.get('action') or ''
                if not action:
                    return
                for sid_, value in pending.items():      # an action can read the settings (a sign-in), so what was changed is saved first
                    addon.setSetting(sid_, value)
                pending.clear()
                xbmc.executebuiltin(action)
                return
            xbmc.sleep(100)
            self.fill(keep=n)

    page = Page('IOSSettingsCategory.xml', HERE, 'Default', '1080i')
    page.doModal()
    del page


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '')
