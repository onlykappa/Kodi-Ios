"""The AllDebrid / TorBox code sheet (owner-approved docs/design/debrid-signin-mockups.html screens 2-3, 2026-12-06): the same sheet Drive and Trakt use,
drawn by signin_dialogs.py. The sign-in flow (debrid_signin_ui / torbox_signin_ui) still calls choose(spec) and gets the same answers: 1 for Open link,
anything else for Cancel. A spec with no `signin` block (the signed-in sheet, the subscription sheet) goes to the ordinary choice sheet.
Kodi-free except for the injected xbmcgui, so the rules are tested on the host."""
import os

BACK_KEYS = (9, 10, 92, 110)
OPEN, CANCEL = 1004, 1003


def properties(block):
    """Window properties of a spec's `signin` block (pure)."""
    return {'KodiIOS.code': str(block.get('code') or ''), 'KodiIOS.expires': str(block.get('expires') or ''), 'KodiIOS.direct': ''}


def answer(control, can_open):
    """The flow's answer for a tapped control: 1 Open link, -1 Cancel, None for anything else."""
    if control == OPEN and can_open:
        return 1
    if control == CANCEL:
        return -1
    return None


def _log(text):
    try:
        import xbmc
        xbmc.log(text, xbmc.LOGINFO)
    except Exception:
        pass


def choose(spec, fallback, xbmcgui=None, path=None):
    block = spec.get('signin')
    if not block:
        return fallback(spec)
    try:
        if xbmcgui is None:
            import xbmcgui
        props, can_open = properties(block), bool(block.get('can_open'))

        class Sheet(xbmcgui.WindowXMLDialog):
            def onInit(self):
                self.answer = -1
                for key, value in props.items():
                    self.setProperty(key, value)
                try:
                    self.setFocusId(OPEN if can_open else CANCEL)
                except Exception:
                    pass

            def onClick(self, control):
                picked = answer(control, can_open)
                if picked is not None:
                    self.answer = picked
                    self.close()

            def onAction(self, action):
                if action.getId() in BACK_KEYS:
                    self.answer = -1
                    self.close()

        _log('Kodi iOS sign-in sheet: %s opened' % block['window'])
        sheet = Sheet(block['window'], path or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Default', '1080i')
        try:
            sheet.doModal()
            picked = getattr(sheet, 'answer', -1)
            _log('Kodi iOS sign-in sheet: %s closed (%s)' % (block['window'], 'Open link' if picked == 1 else 'Cancel or closed by the sign-in'))
            return picked
        finally:
            del sheet
    except Exception as error:
        try:
            import xbmc
            xbmc.log('Kodi iOS sign-in sheet: %s did not open (%s); the plain sheet is shown' % (block.get('window'), type(error).__name__), xbmc.LOGWARNING)
        except Exception:
            pass
        return fallback(spec)        # the sheet could not open: the old choice sheet still signs in
